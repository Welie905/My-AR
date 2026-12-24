using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 圖鑑（貼紙簿）：每種泡泡物品一格。收集過的顯示貼紙、名稱與數量，點一下看物品介紹；沒收集過的只顯示剪影。
/// 掛在圖鑑面板上，面板每次打開（OnEnable）就重新整理。
/// </summary>
public class CodexUI : MonoBehaviour
{
    [SerializeField] private GameManager game;
    [SerializeField] private Bubble[] entries;          // 圖鑑收錄的物品，通常和 BubbleSpawner 的 Bubble Prefabs 相同（不用重複）
    [SerializeField] private RectTransform slotContainer;
    [SerializeField] private Button slotTemplate;       // 停用的格子範本：底下要有 Text（名稱），可選 Image 子物件 "Icon"
    [SerializeField] private GameObject detailPanel;    // 點格子後跳出的物品介紹，整個面板也是按鈕，點了就關
    [SerializeField] private Text detailText;
    [SerializeField] private Text detailTitleText;
    [SerializeField] private Text detailMetaText;       // 「河川廢棄物・已收集 3 個」
    [SerializeField] private Image detailIcon;
    [SerializeField] private Text progressText;         // 「12 / 15」
    [SerializeField] private Color lockedColor = new Color(0.03f, 0.2f, 0.19f, 0.45f); // 還沒收集到的剪影顏色
    [SerializeField] private Button detailCloseButton;

    [SerializeField] private AudioSource sfx;            // 可留空
    [SerializeField] private AudioClip flipSound;        // 第一次收集到的物品翻成貼紙的聲音
    [SerializeField] private float minSlotHeight = 290f; // 格子最矮多高；一頁放得下時會自動長高，剛好填滿整頁，放不下才捲動

    private const float FlipTime = 0.5f;

    // 等著從剪影翻成貼紙的格子
    private class Reveal
    {
        public Image Icon;
        public Text Label;
        public string Name;
        public UIBurst Burst;
        public float At;
        public bool Started, Turned;
    }

    private readonly List<Button> slots = new List<Button>();
    private readonly List<Reveal> reveals = new List<Reveal>();
    private readonly HashSet<string> seen = new HashSet<string>(); // 已經翻開過的，再打開圖鑑時直接顯示
    private int found;

    private void OnEnable()
    {
        if (game == null || slotContainer == null || slotTemplate == null)
        {
            Debug.LogError($"{name}: CodexUI 欄位沒指派完整。", this);
            enabled = false;
            return;
        }
        if (detailCloseButton != null) detailCloseButton.onClick.AddListener(SlideDetailAway);
        CloseDetail();
        Rebuild();
    }

    private void OnDisable()
    {
        if (detailCloseButton != null) detailCloseButton.onClick.RemoveListener(SlideDetailAway);
        ClearSlots();
    }

    // 安全區域、手機螢幕比例都會改變一頁的高度，所以排版後再算；數值沒變時 Grid 不會重排。
    private void LateUpdate()
    {
        for (int i = reveals.Count - 1; i >= 0; i--) if (Flip(reveals[i])) reveals.RemoveAt(i);
        GridLayoutGroup grid = slotContainer.GetComponent<GridLayoutGroup>();
        int rows = Mathf.CeilToInt(slots.Count / (float)grid.constraintCount);
        if (rows == 0) return;
        float pageHeight = ((RectTransform)slotContainer.parent).rect.height;
        float slotHeight = (pageHeight - grid.padding.vertical - grid.spacing.y * (rows - 1)) / rows;
        grid.cellSize = new Vector2(grid.cellSize.x, Mathf.Max(minSlotHeight, Mathf.Floor(slotHeight)));
    }

    private void Rebuild()
    {
        ClearSlots();
        found = 0;
        foreach (Bubble entry in entries)
        {
            if (entry == null) continue;
            int count = game.DiscoveredCount(entry.ItemName);
            Button slot = Instantiate(slotTemplate, slotContainer);
            slot.gameObject.SetActive(true);
            Text label = slot.GetComponentInChildren<Text>();
            string title = $"{entry.ItemName} ×{count}";
            bool isNew = count > 0 && entry.Icon != null && seen.Add(entry.ItemName); // 第一次看到：先放剪影，等一下翻開
            bool open = count > 0 && !isNew;
            label.text = open ? title : "？";

            Transform iconTransform = slot.transform.Find("Icon");
            if (iconTransform != null)
            {
                Image icon = iconTransform.GetComponent<Image>();
                icon.sprite = entry.Icon;
                icon.enabled = entry.Icon != null;
                icon.color = open ? Color.white : lockedColor;
                iconTransform.localRotation = Quaternion.Euler(0f, 0f, (slots.Count * 2 % 5 - 2) * 3f); // 像手貼的，每張歪一點點
                if (isNew)
                {
                    reveals.Add(new Reveal
                    {
                        Icon = icon, Label = label, Name = title, Burst = slot.GetComponentInChildren<UIBurst>(),
                        At = Time.unscaledTime + 0.55f + reveals.Count * 0.32f // 等水波退掉，再一張一張翻
                    });
                }
            }

            slot.interactable = count > 0;
            Bubble captured = entry;
            slot.onClick.AddListener(() => ShowDetail(captured, count));
            slots.Add(slot);
            if (open) found++;
        }
        ShowProgress();
    }

    private void ShowProgress()
    {
        if (progressText != null) progressText.text = $"{found} / {slots.Count}";
    }

    // 翻面：壓扁成一條線時換成彩色貼紙，再展開。翻完回傳 true。
    private bool Flip(Reveal r)
    {
        float k = (Time.unscaledTime - r.At) / FlipTime;
        if (k < 0f) return false;
        if (!r.Started)
        {
            r.Started = true;
            if (sfx != null && flipSound != null) sfx.PlayOneShot(flipSound);
        }
        if (!r.Turned && k >= 0.4f)
        {
            r.Turned = true;
            r.Icon.color = Color.white;
            r.Label.text = r.Name;
            if (r.Burst != null) r.Burst.Play();
            found++;
            ShowProgress();
        }
        k = Mathf.Clamp01(k);
        float width = k < 0.4f ? Mathf.Cos(k / 0.4f * Mathf.PI * 0.5f) : Mathf.Sin((k - 0.4f) / 0.6f * Mathf.PI * 0.5f);
        float size = 1f + 0.28f * Mathf.Sin(k * Mathf.PI);
        r.Icon.transform.localScale = new Vector3(width * size, size, 1f);
        return k >= 1f;
    }

    // 格子是動態產生的，銷毀時一起移除監聽。
    private void ClearSlots()
    {
        foreach (Button slot in slots)
        {
            if (slot == null) continue;
            slot.onClick.RemoveAllListeners();
            Destroy(slot.gameObject);
        }
        slots.Clear();
        reveals.Clear();
    }

    private void ShowDetail(Bubble entry, int count)
    {
        if (detailPanel == null || detailText == null) return;
        string kind = entry.IsLostItem ? "小學生遺失物" : "河川廢棄物";
        detailText.text = entry.EcoFact;
        if (detailTitleText != null) detailTitleText.text = entry.ItemName;
        if (detailMetaText != null) detailMetaText.text = $"{kind}・已收集 {count} 個";
        if (detailIcon != null) detailIcon.sprite = entry.Icon;
        detailPanel.SetActive(true);
    }

    private void SlideDetailAway()
    {
        if (detailPanel != null) UIMotion.Close(detailPanel);
    }

    private void CloseDetail()
    {
        if (detailPanel != null) detailPanel.SetActive(false);
    }
}
