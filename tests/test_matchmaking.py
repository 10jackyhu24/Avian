from collections import deque
import os
import unittest
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError

from backend.matchmaker import main as matchmaker


class MatchmakingTests(unittest.TestCase):
    def setUp(self):
        state = patch.multiple(
            matchmaker,
            queue=deque(),
            matches_by_user_id={},
            rooms_by_id={},
            next_room_id=1,
            next_seed=100000,
        )
        self.addCleanup(state.stop)
        state.start()

        environment = patch.dict(os.environ, {"ROOM_MODE": "static", "PLAYERS_PER_MATCH": "4"})
        self.addCleanup(environment.stop)
        environment.start()

    def join(self, user_id, party_size=None, **options):
        body = {"user_id": user_id, "username": f"player-{user_id}", **options}
        if party_size is not None:
            body["party_size"] = party_size
        return matchmaker.join_match(matchmaker.JoinRequest(**body))

    def test_interleaved_group_sizes_match_and_report_progress_independently(self):
        for user_id, party_size in ((1, 4), (2, 3), (3, 2), (4, 3), (5, 4), (8, None)):
            self.assertEqual(self.join(user_id, party_size)["status"], "queued")

        self.assertEqual(matchmaker.match_status(4), {
            "status": "queued", "party_size": 3, "queue_size": 2, "queue_position": 2,
        })
        self.assertEqual(matchmaker.queue_size()["queue_size"], 6)

        for user_id, party_size, expected_players in (
            (6, 2, [3, 6]),
            (7, 3, [2, 4, 7]),
            (9, 4, [1, 5, 8, 9]),
        ):
            match = self.join(user_id, party_size)
            self.assertEqual(match["status"], "matched")
            self.assertEqual(match["party_size"], party_size)
            self.assertEqual([player["user_id"] for player in match["players"]], expected_players)
            for player_id in expected_players:
                self.assertEqual(matchmaker.match_status(player_id)["room_id"], match["room_id"])

        self.assertEqual(matchmaker.queue_size()["queue_size"], 0)

    def test_rejoining_at_another_size_moves_the_account(self):
        self.join(1, 4)
        self.join(2, 4)
        self.join(1, 2, replace_queued_request=True)
        self.assertEqual(matchmaker.match_status(2)["queue_size"], 1)
        self.assertEqual(matchmaker.queue_size()["queue_size"], 2)
        self.assertEqual(self.join(3, 2)["party_size"], 2)

    def test_changing_size_keeps_a_match_that_already_formed(self):
        self.join(1, 2)
        match = self.join(2, 2)
        replacement = self.join(1, 3, replace_queued_request=True)

        self.assertEqual(replacement, match)
        self.assertEqual(matchmaker.queue_size()["queue_size"], 0)

    def test_cleaning_up_an_old_room_keeps_the_new_match(self):
        self.join(1, 2)
        first = self.join(2, 2)
        self.join(1, 2)
        second = self.join(3, 2)

        matchmaker.remove_room_from_memory(first["room_id"])

        self.assertEqual(matchmaker.match_status(1)["room_id"], second["room_id"])

    def test_invalid_party_sizes_fail_validation(self):
        for value in (1, 5, 2.5, "2", True):
            with self.subTest(party_size=value), self.assertRaises(ValidationError):
                self.join(1, value)
        self.assertEqual(matchmaker.queue_size()["queue_size"], 0)

    def test_failed_room_creation_keeps_other_players_queued(self):
        self.join(1, 2)
        self.join(2, 3)
        with patch.object(matchmaker, "create_match_room", side_effect=HTTPException(503)):
            with self.assertRaises(HTTPException):
                self.join(3, 2)

        self.assertEqual(matchmaker.match_status(1)["queue_size"], 1)
        self.assertEqual(matchmaker.match_status(2)["queue_size"], 1)
        self.assertEqual(self.join(3, 2)["status"], "matched")

    def test_every_member_of_a_two_player_room_must_choose_a_character(self):
        self.join(1, 2)
        self.join(2, 2)

        first = matchmaker.select_character(
            matchmaker.CharacterSelectionRequest(user_id=1, character_id="character-1"),
        )
        self.assertEqual(first["player_count"], 2)
        self.assertFalse(first["all_ready"])
        second = matchmaker.select_character(
            matchmaker.CharacterSelectionRequest(user_id=2, character_id="character-2"),
        )
        self.assertTrue(second["all_ready"])

    def test_legacy_requests_preserve_the_configured_fallback(self):
        with patch.dict(os.environ, {"PLAYERS_PER_MATCH": "5"}):
            for user_id in range(1, 5):
                queued = self.join(user_id)
                self.assertEqual(queued["status"], "queued")
                self.assertEqual(queued["party_size"], 5)
            self.assertEqual(self.join(5)["party_size"], 5)


if __name__ == "__main__":
    unittest.main()
