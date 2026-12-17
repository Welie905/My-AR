using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>
/// 滑鼠點擊或手指觸控時，從 AR 相機往點擊位置發射線，打到泡泡就戳破。
/// </summary>
public class BubbleTapInput : MonoBehaviour
{
    [SerializeField] private Camera arCamera;
    [SerializeField] private InputActionReference tapAction;   // BubbleControls/Gameplay/Tap
    [SerializeField] private InputActionReference pointAction; // BubbleControls/Gameplay/Point
    [SerializeField] private LayerMask bubbleLayers = ~0;
    [SerializeField] private float maxDistance = 20f;

    private void OnEnable()
    {
        if (tapAction == null || pointAction == null)
        {
            Debug.LogError($"{name}: BubbleTapInput 未指派 Tap / Point Action。", this);
            enabled = false;
            return;
        }
        tapAction.action.performed += OnTap;
        tapAction.action.Enable();
        pointAction.action.Enable();
    }

    private void OnDisable()
    {
        if (tapAction == null || pointAction == null) return;
        tapAction.action.performed -= OnTap;
        tapAction.action.Disable();
        pointAction.action.Disable();
    }

    // shortcut: 沒擋 UI，點在按鈕上也會往後打射線；若 HUD 按鈕擋到泡泡區再加 UI 判斷。
    private void OnTap(InputAction.CallbackContext _)
    {
        Camera cam = arCamera != null ? arCamera : Camera.main;
        if (cam == null) return;

        Ray ray = cam.ScreenPointToRay(pointAction.action.ReadValue<Vector2>());
        if (Physics.Raycast(ray, out RaycastHit hit, maxDistance, bubbleLayers))
        {
            Bubble bubble = hit.collider.GetComponentInParent<Bubble>();
            if (bubble != null) bubble.Pop();
        }
    }
}
