using System;
using UnityEngine;

/// <summary>
/// 掃到圖卡後長出來的小溪：水從中間漫開，河岸、芒草、高架橋、夕陽、白鷺鷥依序立起來。
/// 一開始混濁，撿得越多越清澈，清到底會有魚跳出水面。掛在 ImageTarget 底下，本地座標以公尺計。
/// </summary>
public class RiverScene : MonoBehaviour
{
    private const int DropCount = 6, FishCount = 3; // 與 RiverWater.shader 相同
    private const float TrainEnd = 0.4f, JumpTime = 0.8f, JumpHeight = 0.08f;

    [Serializable]
    private struct Part
    {
        public Transform Root;
        public float At; // 水開始漫開後幾秒立起來
    }

    [SerializeField] private Camera arCamera;
    [SerializeField] private int itemsToClean = 36;    // 撿到幾件時水完全變清
    [SerializeField] private Renderer water;
    [SerializeField] private float fillTime = 1.6f;    // 水漫開要幾秒
    [SerializeField] private Part[] parts;
    [SerializeField] private Transform egret;          // World Space Canvas，會轉向相機
    [SerializeField] private Transform egretFeet;      // 腳邊每隔一陣子盪一圈水波
    [SerializeField] private Renderer train;
    [SerializeField] private float trainSpeed = 0.15f; // 公尺／秒
    [SerializeField] private float trainPause = 6f;
    [SerializeField] private Transform jumpingFish;
    [SerializeField] private Transform sun;            // 必須也在 parts 裡；相機繞到後面時收起來，才不會擋住溪水

    private readonly Vector4[] drops = new Vector4[DropCount];
    private readonly Vector4[] fish = new Vector4[FishCount];
    private Vector3[] partScales;
    private MaterialPropertyBlock block;
    private int nextDrop;
    private float shownFor = -1f, clock, clean, feetAt, trainX, jumpAt, jumpLength;
    private Vector3 jumpFrom, jumpDirection, fishScale;

    /// <summary>水現在有多乾淨，0 = 混濁，1 = 清澈。會慢慢追上 CleanGoal。</summary>
    public float Clean => clean;

    /// <summary>照目前撿到的件數，水應該有多乾淨。結算畫面的水色也看這個。</summary>
    public float CleanGoal => GameManager.Instance == null ? 0f : Mathf.Clamp01(GameManager.Instance.Collected.Count / (float)itemsToClean);

    private void Awake()
    {
        block = new MaterialPropertyBlock();
        partScales = new Vector3[parts.Length];
        for (int i = 0; i < parts.Length; i++) partScales[i] = parts[i].Root.localScale;
        fishScale = jumpingFish.localScale;
        Hide();
    }

    private void OnEnable()
    {
        Bubble.Popped += OnPopped;
        Bubble.Surfaced += OnSurfaced;
    }

    private void OnDisable()
    {
        Bubble.Popped -= OnPopped;
        Bubble.Surfaced -= OnSurfaced;
    }

    private void OnPopped(Bubble bubble) => Drop(bubble.transform.position, 2f);  // 大於 1：附近的水會先清一塊
    private void OnSurfaced(Bubble bubble) => Drop(bubble.transform.position, 1f);

    private void Drop(Vector3 world, float strength)
    {
        Vector3 p = transform.InverseTransformPoint(world);
        drops[nextDrop] = new Vector4(p.x, p.z, clock, strength);
        nextDrop = (nextDrop + 1) % DropCount;
    }

    private void Hide()
    {
        shownFor = -1f;
        clean = 0f;
        clock = 0f;
        feetAt = 3f;
        trainX = -TrainEnd;
        jumpAt = float.MaxValue;
        for (int i = 0; i < DropCount; i++) drops[i] = new Vector4(0f, 0f, -100f, 0f);
        foreach (Part part in parts) part.Root.localScale = Vector3.zero;
        jumpingFish.localScale = Vector3.zero;
        UpdateWater(0f);
    }

    private void LateUpdate()
    {
        GameManager game = GameManager.Instance;
        bool show = game != null && game.State != GameState.Menu && game.State != GameState.WaitingForTarget;
        if (!show)
        {
            if (shownFor >= 0f) Hide();
            return;
        }
        if (!game.IsTargetVisible) return; // 圖卡離開畫面就停住，回來接著長
        shownFor = Mathf.Max(0f, shownFor) + Time.deltaTime;
        clock += Time.deltaTime;

        float target = CleanGoal;
        clean = Mathf.MoveTowards(clean, target, Time.deltaTime * (target > clean ? 0.12f : 0.8f));

        for (int i = 0; i < parts.Length; i++)
        {
            parts[i].Root.localScale = partScales[i] * EaseOutBack(Mathf.Clamp01((shownFor - parts[i].At) / 0.6f));
        }
        float behind = transform.InverseTransformPoint(arCamera.transform.position).z - sun.localPosition.z;
        sun.localScale *= Mathf.SmoothStep(1f, 0f, behind / 0.08f + 1f);
        if (clock > feetAt)
        {
            feetAt = clock + UnityEngine.Random.Range(1.6f, 2.6f);
            Drop(egretFeet.position, 0.55f);
        }
        UpdateWater(Mathf.Clamp01((shownFor - 0.3f) / fillTime));
        UpdateTrain();
        UpdateJump();
        FaceCamera(egret);
    }

    private void UpdateWater(float reveal)
    {
        for (int i = 0; i < FishCount; i++)
        {
            float t = clock * (0.42f + 0.07f * i) + i * 2.1f;
            float x = Mathf.Sin(t) * 0.09f, z = Mathf.Sin(t * 1.7f + i) * 0.062f;
            Vector2 heading = new Vector2(Mathf.Cos(t) * 0.09f, Mathf.Cos(t * 1.7f + i) * 0.062f * 1.7f).normalized;
            fish[i] = new Vector4(x, z, heading.x, heading.y);
        }
        water.GetPropertyBlock(block);
        block.SetFloat("_T", clock);
        block.SetFloat("_Clean", clean);
        block.SetFloat("_Reveal", 1f - (1f - reveal) * (1f - reveal));
        block.SetVectorArray("_Drops", drops);
        block.SetVectorArray("_Fish", fish);
        water.SetPropertyBlock(block);
    }

    // 從左邊的山洞出來、開進右邊的山洞；山洞外的部分由 shader 裁掉。
    private void UpdateTrain()
    {
        if (shownFor < 3f) return;
        trainX += trainSpeed * Time.deltaTime;
        if (trainX > TrainEnd) trainX = -TrainEnd - trainSpeed * trainPause;
        Vector3 p = train.transform.localPosition;
        train.transform.localPosition = new Vector3(trainX, p.y, p.z);
        train.GetPropertyBlock(block);
        block.SetFloat("_OffsetX", trainX);
        train.SetPropertyBlock(block);
    }

    private void UpdateJump()
    {
        if (clean < 0.98f)
        {
            jumpAt = clock + 0.5f;
            jumpingFish.localScale = Vector3.zero;
            return;
        }
        float k = (clock - jumpAt) / JumpTime;
        if (k < 0f) return;
        if (jumpLength <= 0f)
        {
            // 沿著畫面的左右方向跳，從任何角度看都是頭朝前
            Vector3 right = transform.InverseTransformDirection(arCamera.transform.right);
            jumpDirection = new Vector3(right.x, 0f, right.z).normalized;
            jumpLength = 0.1f;
            jumpFrom = new Vector3(UnityEngine.Random.Range(-0.05f, 0.05f), water.transform.localPosition.y, UnityEngine.Random.Range(0f, 0.06f)) - jumpDirection * (jumpLength * 0.5f);
            Drop(transform.TransformPoint(jumpFrom), 1.4f);
        }
        if (k >= 1f)
        {
            Drop(transform.TransformPoint(jumpFrom + jumpDirection * jumpLength), 1.4f);
            jumpLength = 0f;
            jumpAt = clock + UnityEngine.Random.Range(4f, 7f);
            jumpingFish.localScale = Vector3.zero;
            return;
        }
        float rise = 4f * (1f - 2f * k) * JumpHeight;
        jumpingFish.localPosition = jumpFrom + jumpDirection * (jumpLength * k) + Vector3.up * (4f * k * (1f - k) * JumpHeight);
        jumpingFish.localRotation = Quaternion.FromToRotation(Vector3.up, Vector3.up * jumpLength - jumpDirection * rise); // 背鰭方向與前進方向垂直
        jumpingFish.localScale = fishScale * Mathf.Clamp01(Mathf.Min(k, 1f - k) * 8f);
    }

    // 像立體書的紙片：左右轉向相機，相機在上方時往後仰一點。
    private void FaceCamera(Transform card)
    {
        Vector3 up = transform.up, away = card.position - arCamera.transform.position;
        // 對齊看的方向而不是相機的位置，手機拿在正上方時才不會歪著站
        Vector3 flat = Vector3.ProjectOnPlane(arCamera.transform.forward + arCamera.transform.up, up);
        if (flat.sqrMagnitude < 1e-6f) return;
        card.rotation = Quaternion.LookRotation(flat.normalized + Vector3.Project(away.normalized, up) * 0.55f, up);
    }

    private static float EaseOutBack(float x)
    {
        float k = x - 1f;
        return 1f + 2.4f * k * k * k + 1.4f * k * k;
    }
}
