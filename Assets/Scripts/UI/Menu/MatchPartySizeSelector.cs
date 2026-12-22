using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

public class MatchPartySizeSelector : MonoBehaviour, IPointerClickHandler {
    [SerializeField] private Slider slider;
    [SerializeField] private TMP_Text valueText;

    private MatchmakingMenu matchmakingMenu;

    private void Awake() {
        matchmakingMenu = FindFirstObjectByType<MatchmakingMenu>();
    }

    private void OnEnable() {
        if (matchmakingMenu != null) {
            slider.SetValueWithoutNotify(matchmakingMenu.SelectedPartySize);
        }
        SelectPartySize(slider.value);
        slider.onValueChanged.AddListener(SelectPartySize);
    }

    private void OnDisable() {
        slider.onValueChanged.RemoveListener(SelectPartySize);
    }

    void IPointerClickHandler.OnPointerClick(PointerEventData eventData) {
        // The selector is a child of the Match button, so it must handle its own clicks.
        eventData.Use();
    }

    private void SelectPartySize(float value) {
        int partySize = Mathf.RoundToInt(value);
        valueText.SetText("Players: {0}", partySize);
        if (matchmakingMenu != null) {
            matchmakingMenu.SelectedPartySize = partySize;
        }
    }
}
