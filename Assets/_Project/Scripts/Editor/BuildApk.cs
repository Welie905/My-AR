using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;

/// <summary>選單「泡泡筏子溪／打包 APK」，輸出到 Builds 資料夾（不會進 Git）。也可以用命令列 -executeMethod BuildApk.Build。</summary>
public static class BuildApk
{
    private const string Output = "Builds/BubbleRiver.apk";

    [MenuItem("泡泡筏子溪/打包 APK")]
    public static void Build()
    {
        // 先擋下來：等 Unity 自己失敗的話，Vuforia 會把設定裡的授權碼清空
        string path = System.IO.Directory.GetCurrentDirectory();
        if (path.Any(c => c > 127)) throw new Exception($"安卓打包不支援中文路徑，請把專案搬到純英文的資料夾再打包。目前位置：{path}");

        EditorUserBuildSettings.buildAppBundle = false;
        BuildReport report = BuildPipeline.BuildPlayer(EditorBuildSettings.scenes, Output, BuildTarget.Android, BuildOptions.None);
        if (report.summary.result != BuildResult.Succeeded) throw new Exception($"打包失敗：{report.summary.totalErrors} 個錯誤，看 Console。");
        if (!UnityEngine.Application.isBatchMode) EditorUtility.RevealInFinder(Output);
    }
}
