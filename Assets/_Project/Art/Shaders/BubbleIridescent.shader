// 肥皂泡效果（Built-in 渲染管線）：中間透明、邊緣亮，邊緣顏色隨角度與時間流動成彩虹色，再加一點高光。
Shader "BubbleRiver/BubbleIridescent"
{
    Properties
    {
        _Tint ("Tint (A = 中間的不透明度)", Color) = (0.85, 0.95, 1, 0.08)
        _RimPower ("Rim Power", Range(0.5, 8)) = 2.5
        _RimStrength ("Rim Strength", Range(0, 3)) = 1.3
        _Iridescence ("Iridescence", Range(0, 1)) = 0.75
        _HueSpeed ("Hue Speed", Float) = 0.12
        _Highlight ("Highlight", Range(0, 2)) = 1.2
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Cull Back

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            fixed4 _Tint;
            half _RimPower, _RimStrength, _Iridescence, _HueSpeed, _Highlight;

            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 normal : TEXCOORD0;
                float3 view : TEXCOORD1;
            };

            v2f vert (appdata_base v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.normal = UnityObjectToWorldNormal(v.normal);
                o.view = WorldSpaceViewDir(v.vertex);
                return o;
            }

            float3 HueToRgb (float h)
            {
                return saturate(abs(frac(h + float3(0, 2.0 / 3.0, 1.0 / 3.0)) * 6 - 3) - 1);
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float3 n = normalize(i.normal);
                float3 v = normalize(i.view);
                float ndv = saturate(dot(n, v));
                float rim = saturate(pow(1 - ndv, _RimPower) * _RimStrength);

                float hue = frac((1 - ndv) * 1.5 + _Time.y * _HueSpeed + dot(n, float3(0.3, 0.6, 0.1)));
                float3 film = lerp(float3(1, 1, 1), HueToRgb(hue), _Iridescence);

                float3 lightDir = normalize(float3(-0.4, 0.8, 0.5));
                float spec = pow(saturate(dot(n, normalize(lightDir + v))), 80) * _Highlight;

                float3 col = lerp(_Tint.rgb, film, rim) + spec;
                float alpha = saturate(_Tint.a + rim * 0.65 + spec);
                return fixed4(col, alpha);
            }
            ENDCG
        }
    }
    FallBack Off
}
