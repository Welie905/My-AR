// 只畫頂點顏色、不受光照影響，跟平面插畫同一種感覺：河岸、石頭、小山、高架橋、高鐵。
// uv = (受光程度, 1) 的部分（小山、石頭）會分成亮、中、暗三塊平塗色。
Shader "BubbleRiver/RiverPaint"
{
    Properties
    {
        _ClipX ("只畫出 |x| 小於這個值的部分（0 = 全部）", Float) = 0
        _OffsetX ("本身的 x 位移", Float) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Geometry" "RenderType" = "Opaque" "IgnoreProjector" = "True" }
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float _ClipX, _OffsetX;
            struct v2f { float4 pos : SV_POSITION; fixed4 color : COLOR; float x : TEXCOORD0; float2 tone : TEXCOORD1; };
            v2f vert(float4 vertex : POSITION, fixed4 color : COLOR, float2 uv : TEXCOORD0)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(vertex);
                o.color = fixed4(GammaToLinearSpace(color.rgb), 1); // 頂點顏色不會自動轉換色彩空間
                o.tone = uv;
                o.x = vertex.x + _OffsetX;
                return o;
            }
            fixed4 frag(v2f i) : SV_Target
            {
                if (_ClipX > 0) clip(_ClipX - abs(i.x));
                float soft = max(fwidth(i.tone.x), 0.001);
                fixed3 tone = lerp(i.color.rgb * fixed3(0.45, 0.6, 0.58), i.color.rgb, smoothstep(0.24 - soft, 0.24 + soft, i.tone.x));
                tone = lerp(tone, lerp(i.color.rgb, fixed3(0.85, 0.96, 0.88), 0.4), smoothstep(0.8 - soft, 0.8 + soft, i.tone.x));
                return fixed4(lerp(i.color.rgb, tone, i.tone.y), 1);
            }
            ENDCG
        }
    }
}
