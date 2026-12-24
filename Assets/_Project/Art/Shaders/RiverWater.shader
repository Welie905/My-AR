// AR 小溪的水面（Built-in 渲染管線）。一片平面，溪底、魚、光紋都在這裡依視線角度算出深度，不需要真的挖洞。
// 不透明並寫入深度，所以泡泡還在水面下時會被水擋住。座標都是本地座標（公尺），參數由 RiverScene 每格更新。
Shader "BubbleRiver/RiverWater"
{
    Properties
    {
        _Shape ("水域形狀 (RiverShape)", 2D) = "white" {}
        _Bed ("溪底 (RiverBed)", 2D) = "white" {}
        _Ripples ("水紋 (RiverRipples)", 2D) = "gray" {}
        _FishTex ("魚 (FishTop)", 2D) = "black" {}
        _Clear ("清澈水色", Color) = (0.09, 0.56, 0.52, 1)
        _Mud ("混濁水色", Color) = (0.49, 0.44, 0.27, 1)
        _Scum ("髒泡沫", Color) = (0.74, 0.68, 0.47, 1)
        _Sky ("天空倒影", Color) = (0.796, 0.902, 0.855, 1)
        _Sun ("夕陽倒影", Color) = (1, 0.353, 0.212, 1)
        _Paper ("白線", Color) = (0.984, 0.98, 0.953, 1)
        _Depth ("水深", Float) = 0.036
        _Clean ("乾淨程度", Range(0, 1)) = 1
        _Reveal ("水漫開的進度", Range(0, 1)) = 1
        _T ("時間", Float) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Geometry+10" "RenderType" = "Opaque" "IgnoreProjector" = "True" }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "UnityCG.cginc"

            #define SPAN 0.4        // 與 make_river_art.py 相同
            #define SDF_RANGE 0.04
            #define DROPS 6
            #define FISH 3

            sampler2D _Shape, _Bed, _Ripples, _FishTex;
            fixed4 _Clear, _Mud, _Scum, _Sky, _Sun, _Paper;
            float _Depth, _Clean, _Reveal, _T;
            float4 _Drops[DROPS];   // x, z, 開始時間, 強度
            float4 _Fish[FISH];     // x, z, 方向 cos, sin

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 p : TEXCOORD0;
                float3 view : TEXCOORD1; // 相機 → 水面
            };

            v2f vert(float4 vertex : POSITION)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(vertex);
                o.p = vertex.xz;
                o.view = -ObjSpaceViewDir(vertex);
                return o;
            }

            float Shore(float2 p) { return (tex2Dlod(_Shape, float4(p / SPAN + 0.5, 0, 0)).r - 0.5) * 2 * SDF_RANGE; }
            float DepthAt(float2 p) { return _Depth * (0.08 + 0.92 * smoothstep(0, 0.034, Shore(p))); }

            float2 FishUV(float2 p, int f, out float2 inside)
            {
                float2 d = p - _Fish[f].xy;
                float2 l = float2(dot(d, _Fish[f].zw), dot(d, float2(-_Fish[f].w, _Fish[f].z))) / float2(0.048, 0.024);
                l.y += sin(l.x * 5 - _T * 7 + f * 2) * 0.13 * (0.5 - l.x); // 尾巴擺動
                inside = step(abs(l), 0.49);
                return l + 0.5;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                float2 p = i.p;
                float shore = Shore(p);
                clip(shore + 0.004);

                float4 a = tex2D(_Ripples, p * 5.5 + _T * float2(0.045, 0.008));
                float4 b = tex2D(_Ripples, p * 9 + _T * float2(-0.02, 0.035) + 0.37);
                float2 n = a.rg + b.rg - 1;

                // 一開始水從中間漫開
                float front = _Reveal * 0.24 - length(p) - n.x * 0.012;
                clip(front);

                // 水波圈：泡泡冒出、戳破、白鷺鷥腳邊
                float ring = 0, wash = 0;
                for (int k = 0; k < DROPS; k++)
                {
                    float age = _T - _Drops[k].z;
                    float2 d = p - _Drops[k].xy;
                    float r = length(d), life = saturate(1 - age / 1.6) * step(0, age) * _Drops[k].w;
                    float w = r - age * 0.05;
                    float band = exp(-w * w * 160000) + 0.6 * exp(-(w + 0.011) * (w + 0.011) * 200000) * step(0.011, age * 0.05);
                    ring += band * life;
                    n += d / max(r, 0.001) * band * life * 0.8;
                    wash += smoothstep(age * 0.05 + 0.004, age * 0.05 - 0.02, r) * saturate(1.6 - age * 0.8) * step(0, age) * saturate(_Drops[k].w - 1);
                }
                float clean = saturate(_Clean + wash * 0.65);

                // 沿著折射後的視線走到溪底；岸邊淺、中間深，走兩步就夠準
                float3 v = normalize(i.view);
                float2 slope = v.xz / max(-v.y, 0.3) * 0.72;
                float depth = DepthAt(p);
                depth = DepthAt(p + slope * depth);
                float2 q = p + slope * depth + n * 0.0035;

                fixed3 col = tex2D(_Bed, q / SPAN + 0.5).rgb;
                float caustic = min(tex2D(_Ripples, q * 7 + _T * float2(0.03, 0.02) + n * 0.02).b, tex2D(_Ripples, q * 6.1 - _T * float2(0.025, 0.03) + 0.2).b + 0.25);
                col *= 0.95 + caustic * 0.9 * clean;

                // 魚：影子落在溪底，本體在半深處
                float2 mid = p + slope * depth * 0.45 + n * 0.004;
                float fishShown = smoothstep(0.35, 0.7, clean);
                fixed4 body = 0;
                float shade = 0;
                UNITY_LOOP
                for (int f = 0; f < FISH; f++)
                {
                    float2 inside;
                    float2 l = FishUV(q - float2(0.004, 0.007), f, inside);
                    shade = max(shade, tex2Dlod(_FishTex, float4(l, 0, 2)).a * inside.x * inside.y);
                    l = FishUV(mid, f, inside);
                    fixed4 c = tex2Dlod(_FishTex, float4(l, 0, 0.5)) * inside.x * inside.y;
                    body = lerp(body, c, c.a);
                }
                col *= 1 - shade * fishShown * 0.5;

                // 水越深顏色越重；越髒越看不到底
                float path = depth / max(-v.y, 0.45);
                float blotch = a.r * 0.6 + tex2D(_Ripples, p * 2.1 + _T * float2(0.012, 0.004)).g * 0.8;
                fixed3 water = lerp(_Mud.rgb * (0.72 + 0.4 * blotch), _Clear.rgb, smoothstep(0.15, 0.7, clean));
                col *= exp(-path * float3(34, 3.5, 7.5)); // 紅光先被吸收，所以清水是青綠色
                col = lerp(water, col, exp(-path * lerp(260, 5, pow(clean, 0.5))));
                col = lerp(col, lerp(water, body.rgb, 0.85), body.a * fishShown);

                // 水面：天空倒影、夕陽碎光、白色水紋、岸邊白邊
                float fresnel = pow(1 - saturate(-v.y), 3);
                col = lerp(col, _Sky.rgb, saturate(fresnel * 0.55 + n.y * 0.1) * lerp(0.35, 1, clean));
                float3 bounce = reflect(v, normalize(float3(n.x * 0.05, 1, n.y * 0.3)));
                float glow = saturate(dot(bounce, normalize(float3(0, 0.42, 0.9))));
                float bars = tex2D(_Ripples, p * float2(2.2, 15) + _T * float2(0.02, 0.05)).g;
                col = lerp(col, _Sun.rgb, smoothstep(0, 0.05, bars - lerp(1, 0.5, smoothstep(0.93, 0.99, glow))) * 0.85 * lerp(0.15, 1, clean));
                float dash = tex2D(_Ripples, p * float2(3.2, 5) + _T * float2(-0.02, 0) + n * 0.012).a;
                col = lerp(col, _Paper.rgb, dash * lerp(0.18, 0.7, clean));

                // 漂浮的髒泡沫，撿得越多越少
                float dirt = 1 - clean;
                float foam = tex2D(_Ripples, p * 5.2 + _T * float2(0.02, 0.003) + 0.6).r + (a.g - 0.5) * 0.5;
                float edge = lerp(1.15, 0.78, dirt);
                col = lerp(col, _Scum.rgb * 0.62, smoothstep(edge - 0.02, edge, foam) * dirt);
                col = lerp(col, _Scum.rgb * 0.85, smoothstep(edge + 0.02, edge + 0.04, foam) * dirt);

                float lap = 0.0028 + 0.0012 * sin(_T * 1.3 + p.x * 40) + n.x * 0.002;
                float line1 = smoothstep(lap + 0.0008, lap, shore) + smoothstep(0.0012, 0, abs(shore - lap - 0.0045)) * 0.45;
                line1 = max(line1, smoothstep(0.007, 0.004, front) * step(_Reveal, 0.999));
                col = lerp(col, lerp(_Scum.rgb, _Paper.rgb, clean), saturate(line1 + ring * 0.75));
                return fixed4(col, 1);
            }
            ENDCG
        }
    }
}
