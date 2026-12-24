using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.UI;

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

    private readonly List<RaycastResult> uiHits = new List<RaycastResult>();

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

    private void OnTap(InputAction.CallbackContext context)
    {
        Camera cam = arCamera != null ? arCamera : Camera.main;
        if (cam == null) return;

        // 滑鼠和觸控同時存在時，Point Action 可能回傳另一個裝置的位置，所以直接讀觸發這次點擊的裝置。
        Vector2 point = context.control.device is Pointer pointer
            ? pointer.position.ReadValue()
            : pointAction.action.ReadValue<Vector2>();
        if (IsOverButton(point)) return;

        Ray ray = cam.ScreenPointToRay(point);
        if (Physics.Raycast(ray, out RaycastHit hit, maxDistance, bubbleLayers))
        {
            Bubble bubble = hit.collider.GetComponentInParent<Bubble>();
            if (bubble != null) bubble.Pop();
        }
    }

    // 只擋按鈕：計時框等純顯示的 UI 不該讓後面的泡泡點不到。
    private bool IsOverButton(Vector2 point)
    {
        EventSystem events = EventSystem.current;
        if (events == null) return false;

        events.RaycastAll(new PointerEventData(events) { position = point }, uiHits);
        foreach (RaycastResult hit in uiHits)
        {
            if (hit.gameObject.GetComponentInParent<Button>() != null) return true;
        }
        return false;
    }
}
