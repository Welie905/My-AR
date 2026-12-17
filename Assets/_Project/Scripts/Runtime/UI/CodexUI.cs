using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 圖鑑：每種泡泡物品一格。收集過的會顯示名稱、數量（有 Icon 就顯示圖），點一下看物品介紹；沒收集過的顯示「？」。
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
    [SerializeField] private Button detailCloseButton;

    private readonly List<Button> slots = new List<Button>();

    private void OnEnable()
    {
        if (game == null || slotContainer == null || slotTemplate == null)
        {
            Debug.LogError($"{name}: CodexUI 欄位沒指派完整。", this);
            enabled = false;
            return;
        }
        if (detailCloseButton != null) detailCloseButton.onClick.AddListener(CloseDetail);
        CloseDetail();
        Rebuild();
    }

    private void OnDisable()
    {
        if (detailCloseButton != null) detailCloseButton.onClick.RemoveListener(CloseDetail);
        ClearSlots();
    }

    private void Rebuild()
    {
        ClearSlots();
        foreach (Bubble entry in entries)
        {
            if (entry == null) continue;
            int count = game.DiscoveredCount(entry.ItemName);
            Button slot = Instantiate(slotTemplate, slotContainer);
            slot.gameObject.SetActive(true);
            slot.GetComponentInChildren<Text>().text = count > 0 ? $"{entry.ItemName}\n×{count}" : "？";

            Transform iconTransform = slot.transform.Find("Icon");
            if (iconTransform != null)
            {
                Image icon = iconTransform.GetComponent<Image>();
                icon.sprite = entry.Icon;
                icon.enabled = count > 0 && entry.Icon != null;
            }

            slot.interactable = count > 0;
            Bubble captured = entry;
            slot.onClick.AddListener(() => ShowDetail(captured, count));
            slots.Add(slot);
        }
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
    }

    private void ShowDetail(Bubble entry, int count)
    {
        if (detailPanel == null || detailText == null) return;
        string kind = entry.IsLostItem ? "小學生遺失物" : "河川廢棄物";
        detailText.text = $"{entry.ItemName}\n{kind}　已收集 {count} 個\n\n{entry.EcoFact}";
        detailPanel.SetActive(true);
    }

    private void CloseDetail()
    {
        if (detailPanel != null) detailPanel.SetActive(false);
    }
}
