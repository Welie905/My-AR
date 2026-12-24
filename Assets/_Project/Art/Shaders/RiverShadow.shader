// 小溪落在桌面上的柔和陰影，讓它看起來真的放在桌上。
Shader "BubbleRiver/RiverShadow"
{
    Properties
    {
        [NoScaleOffset] _MainTex ("Texture", 2D) = "white" {}
        _Color ("Color", Color) = (1, 1, 1, 0.5)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent-100" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            SetTexture [_MainTex] { constantColor [_Color] combine texture * constant }
        }
    }
}
