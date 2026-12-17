using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>按鈕按下時縮一下、放開彈回，點擊時播音效。掛在有 Button 的物件上。</summary>
[RequireComponent(typeof(Button))]
public class ButtonFeel : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler, IPointerClickHandler
{
    [SerializeField] private AudioSource sfx;        // 共用的介面音效 AudioSource，可留空
    [SerializeField] private AudioClip clickSound;
    [SerializeField] private float pressedScale = 0.92f;
    [SerializeField] private float speed = 18f;

    private Button button;
    private float target = 1f;

    private void Awake() => button = GetComponent<Button>();

    private void OnDisable()
    {
        target = 1f;
        transform.localScale = Vector3.one;
    }

    private void Update()
    {
        float s = Mathf.Lerp(transform.localScale.x, target, 1f - Mathf.Exp(-speed * Time.unscaledDeltaTime));
        transform.localScale = new Vector3(s, s, 1f);
    }

    public void OnPointerDown(PointerEventData e) { if (button.interactable) target = pressedScale; }
    public void OnPointerUp(PointerEventData e) => target = 1f;
    public void OnPointerExit(PointerEventData e) => target = 1f;

    public void OnPointerClick(PointerEventData e)
    {
        if (button.interactable && sfx != null && clickSound != null) sfx.PlayOneShot(clickSound);
    }
}
