using NUnit.Framework;

public class PlayerVitalsMathTests {
    private const float Maximum = 100f;
    private const float SprintSeconds = 3f;
    private const float RecoverySeconds = 8f;

    [Test]
    public void DamageStopsAtZeroAndNonPositiveDamageDoesNothing() {
        Assert.That(PlayerHealthMath.AfterDamage(100f, 25f), Is.EqualTo(75f));
        Assert.That(PlayerHealthMath.AfterDamage(75f, 100f), Is.EqualTo(0f));
        Assert.That(PlayerHealthMath.AfterDamage(75f, 0f), Is.EqualTo(75f));
        Assert.That(PlayerHealthMath.AfterDamage(75f, -5f), Is.EqualTo(75f));
    }

    [Test]
    public void RespawnRestoresHealth() {
        float health = PlayerHealthMath.RestoreOnRespawn(Maximum);
        Assert.That(health, Is.EqualTo(Maximum));
    }

    [Test]
    public void SprintExhaustsAfterThreeSecondsAndReleaseRecoversInEightSeconds() {
        float stamina = Maximum;
        for (int frame = 0; frame < 180; frame++) {
            stamina = Step(stamina, true, true, 1f / 60f, out float sprintFraction);
            Assert.That(sprintFraction, Is.EqualTo(1f).Within(0.001f));
        }
        Assert.That(stamina, Is.EqualTo(0f).Within(0.001f));

        stamina = Step(stamina, true, false, 8f, out float stoppedFraction);
        Assert.That(stamina, Is.EqualTo(0f).Within(0.001f), "Holding sprint while stationary does not recover stamina.");
        Assert.That(stoppedFraction, Is.Zero);

        stamina = Step(stamina, false, true, 4f, out float walkingFraction);
        Assert.That(stamina, Is.EqualTo(50f).Within(0.001f));
        Assert.That(walkingFraction, Is.Zero);

        stamina = Step(stamina, false, false, 4f, out _);
        Assert.That(stamina, Is.EqualTo(Maximum).Within(0.001f));
        stamina = Step(stamina, false, false, 8f, out _);
        Assert.That(stamina, Is.EqualTo(Maximum), "Recovery cannot exceed the maximum.");
    }

    [Test]
    public void LongFrameSprintsOnlyForRemainingStamina() {
        float stamina = Step(Maximum, true, true, 4f, out float sprintFraction);
        Assert.That(sprintFraction, Is.EqualTo(0.75f).Within(0.001f));
        Assert.That(stamina, Is.EqualTo(0f).Within(0.001f));
    }

    [Test]
    public void NonPositiveDeltaTimeDoesNotChangeStamina() {
        float stamina = Step(50f, false, true, 0f, out float sprintFraction);
        Assert.That(stamina, Is.EqualTo(50f));
        Assert.That(sprintFraction, Is.Zero);
    }

    private static float Step(float stamina, bool runRequested, bool isMoving, float deltaTime,
        out float sprintFraction) {
        return PlayerVitalsMath.UpdateStamina(stamina, Maximum, runRequested, isMoving, deltaTime,
            SprintSeconds, RecoverySeconds, out sprintFraction);
    }
}
