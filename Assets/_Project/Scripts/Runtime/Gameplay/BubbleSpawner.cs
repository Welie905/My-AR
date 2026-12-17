using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 遊戲進行中且圖卡在畫面內時，在圖卡上方隨機位置持續補泡泡。
/// 掛在 ImageTarget 底下（或指定 spawnRoot = ImageTarget），泡泡會跟著圖卡移動。
/// </summary>
public class BubbleSpawner : MonoBehaviour
{
    [SerializeField] private Bubble[] bubblePrefabs;
    [SerializeField] private Transform spawnRoot;                       // 留空 = 本物件
    [SerializeField] private Vector2 areaSize = new Vector2(0.8f, 0.5f); // spawnRoot 本地座標的 X、Z 範圍
    [SerializeField] private Vector2 heightRange = new Vector2(0.05f, 0.2f);
    [SerializeField] private int maxBubbles = 6;
    [SerializeField] private float spawnInterval = 1.2f;
    [SerializeField] private float minSpacing = 0.05f;                  // 泡泡中心最小距離（本地座標）；需大於泡泡直徑 + 上下漂浮幅度
    [SerializeField] private int placementTries = 12;                   // 找不到空位就跳過這次，下個間隔再試

    private readonly List<Bubble> alive = new List<Bubble>();
    private float nextSpawnTime;

    private Transform Root => spawnRoot != null ? spawnRoot : transform;

    private void Update()
    {
        GameManager game = GameManager.Instance;
        if (game == null || !game.IsRunning || bubblePrefabs == null || bubblePrefabs.Length == 0) return;

        alive.RemoveAll(b => b == null);
        if (alive.Count >= maxBubbles || Time.time < nextSpawnTime) return;

        nextSpawnTime = Time.time + spawnInterval;
        Bubble prefab = bubblePrefabs[Random.Range(0, bubblePrefabs.Length)];
        if (prefab == null) return;

        if (!TryFindFreeSpot(out Vector3 spot)) return;

        Bubble bubble = Instantiate(prefab, Root);
        bubble.transform.localPosition = spot;
        alive.Add(bubble);
    }

    private bool TryFindFreeSpot(out Vector3 spot)
    {
        for (int i = 0; i < placementTries; i++)
        {
            spot = new Vector3(
                Random.Range(-areaSize.x, areaSize.x) * 0.5f,
                Random.Range(heightRange.x, heightRange.y),
                Random.Range(-areaSize.y, areaSize.y) * 0.5f);
            if (IsFree(spot)) return true;
        }
        spot = default;
        return false;
    }

    private bool IsFree(Vector3 spot)
    {
        foreach (Bubble other in alive)
        {
            // 泡泡直接生在 Root 底下，localPosition 就是 Root 本地座標
            if ((other.transform.localPosition - spot).sqrMagnitude < minSpacing * minSpacing) return false;
        }
        return true;
    }

    public void Clear()
    {
        foreach (Bubble bubble in alive)
        {
            if (bubble != null) Destroy(bubble.gameObject);
        }
        alive.Clear();
    }

    // 選取物件時在 Scene 視窗畫出泡泡生成範圍，方便對照圖卡大小調整。
    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.cyan;
        Gizmos.matrix = Root.localToWorldMatrix;
        float midHeight = (heightRange.x + heightRange.y) * 0.5f;
        Gizmos.DrawWireCube(new Vector3(0f, midHeight, 0f),
            new Vector3(areaSize.x, heightRange.y - heightRange.x, areaSize.y));
    }
}
