// 立體書的紙片：芒草、夕陽、跳出水面的魚。永遠面向相機，相機在上方時會往後仰一點，才不會變成一條線。
Shader "BubbleRiver/RiverCutout"
{
    Properties
    {
        [NoScaleOffset] _MainTex ("Texture", 2D) = "white" {}
        _Color ("Color", Color) = (1, 1, 1, 1)
        _Sway ("搖擺幅度", Float) = 0
        _Tilt ("後仰程度", Range(0, 1)) = 0.45
    }
    SubShader
    {
        Tags { "Queue" = "Transparent-10" "RenderType" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        ZWrite Off
        Cull Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            fixed4 _Color;
            float _Sway, _Tilt;
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
            v2f vert(float4 vertex : POSITION, float2 uv : TEXCOORD0)
            {
                // 物件的 y 軸 = 往上長的方向；x 軸轉到與視線垂直
                float3 origin = unity_ObjectToWorld._m03_m13_m23;
                float3 up = normalize(unity_ObjectToWorld._m01_m11_m21);
                float2 size = float2(length(unity_ObjectToWorld._m00_m10_m20), length(unity_ObjectToWorld._m01_m11_m21));
                float3 toCam = normalize(_WorldSpaceCameraPos - origin);
                float3 camUp = UNITY_MATRIX_V[1].xyz;
                float3 flatUp = normalize(camUp - toCam * dot(camUp, toCam));
                up = normalize(lerp(up, flatUp, _Tilt * saturate(dot(toCam, up))));
                float3 right = normalize(cross(toCam, up));
                float sway = sin(_Time.y * 1.4 + dot(origin, float3(60, 0, 45))) * _Sway * uv.y * uv.y;
                float3 world = origin + right * ((vertex.x + sway) * size.x) + up * (vertex.y * size.y);
                v2f o;
                o.pos = mul(UNITY_MATRIX_VP, float4(world, 1));
                o.uv = uv;
                return o;
            }
            fixed4 frag(v2f i) : SV_Target { return tex2D(_MainTex, i.uv) * _Color; }
            ENDCG
        }
    }
}
