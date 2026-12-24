using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>按鈕像泡泡一樣軟：出現時彈一下，按下去壓扁，放開晃兩下恢復；點擊時播音效。掛在有 Button 的物件上。</summary>
[RequireComponent(typeof(Button))]
public class ButtonFeel : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler, IPointerClickHandler
{
    [SerializeField] private AudioSource sfx;        // 共用的介面音效 AudioSource，可留空
    [SerializeField] private AudioClip clickSound;
    [SerializeField] private float pressedScale = 0.92f;
    [SerializeField] private float stiffness = 420f; // 彈回來的力道，越大越快
    [SerializeField] private float damping = 17f;    // 越小晃越多下

    private Button button;
    private float target = 1f;
    private float size = 1f;
    private float velocity;

    private void Awake() => button = GetComponent<Button>();

    private void OnEnable()
    {
        size = 0.88f;
        velocity = 0f;
    }

    private void OnDisable()
    {
        target = 1f;
        transform.localScale = Vector3.one;
    }

    private void Update()
    {
        float left = Mathf.Min(Time.unscaledDeltaTime, 0.1f);
        while (left > 0f) // 切成小步算，掉格時也不會越彈越大
        {
            float dt = Mathf.Min(left, 0.01f);
            velocity += ((target - size) * stiffness - velocity * damping) * dt;
            size += velocity * dt;
            left -= dt;
        }
        transform.localScale = new Vector3(1f + (1f - size) * 0.2f, size, 1f);
    }

    public void OnPointerDown(PointerEventData e) { if (button.interactable) target = pressedScale; }
    public void OnPointerUp(PointerEventData e) => target = 1f;
    public void OnPointerExit(PointerEventData e) => target = 1f;

    public void OnPointerClick(PointerEventData e)
    {
        if (button.interactable && sfx != null && clickSound != null) sfx.PlayOneShot(clickSound);
    }
}
