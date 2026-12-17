using UnityEngine;

public static class PlayerVitalsMath {
    // Returns the new stamina and the fraction of this frame spent sprinting.
    public static float UpdateStamina(
        float current, float maximum, bool runRequested, bool isMoving, float deltaTime,
        float sprintDurationSeconds, float recoverySeconds, out float sprintFraction) {
        sprintFraction = 0f;
        if (deltaTime <= 0f) return current;

        if (!runRequested) {
            return Mathf.MoveTowards(current, maximum,
                maximum * deltaTime / Mathf.Max(0.1f, recoverySeconds));
        }

        if (!isMoving || current <= 0f) return current;

        float duration = Mathf.Max(0.1f, sprintDurationSeconds);
        float sprintTime = Mathf.Min(deltaTime, current / maximum * duration);
        sprintFraction = sprintTime / deltaTime;
        return Mathf.Max(0f, current - maximum * sprintTime / duration);
    }
}
