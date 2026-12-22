// Screen effects for the main camera: a soft bloom (so candy, lamps and glowing things shine),
// gentle colour grading (a touch more colour and contrast, slightly warm) and a soft vignette.
Shader "Hidden/RobinPost"
{
    Properties
    {
        _MainTex ("Source", 2D) = "white" {}
        _BloomTex ("Bloom", 2D) = "black" {}
    }

    CGINCLUDE
    #include "UnityCG.cginc"

    sampler2D _MainTex;
    float4 _MainTex_TexelSize;
    sampler2D _BloomTex;
    float _Threshold;
    float _Knee;
    float _BloomIntensity;
    float _Saturation;
    float _Contrast;
    float _Vignette;
    float _Exposure;
    float4 _Tint;
    float _Shoulder; // brightness above this is eased towards white instead of being cut off

    half3 BoxSample(float2 uv, float delta)
    {
        float4 o = _MainTex_TexelSize.xyxy * float4(-delta, -delta, delta, delta);
        half3 s = tex2D(_MainTex, uv + o.xy).rgb + tex2D(_MainTex, uv + o.zy).rgb
                + tex2D(_MainTex, uv + o.xw).rgb + tex2D(_MainTex, uv + o.zw).rgb;
        return s * 0.25;
    }

    half3 Prefilter(half3 c)
    {
        half brightness = max(c.r, max(c.g, c.b));
        half soft = brightness - _Threshold + _Knee;
        soft = clamp(soft, 0, 2 * _Knee);
        soft = soft * soft / (4 * _Knee + 0.00001);
        half contribution = max(soft, brightness - _Threshold) / max(brightness, 0.00001);
        return c * contribution;
    }

    half4 FragPrefilter(v2f_img i) : SV_Target { return half4(Prefilter(BoxSample(i.uv, 1)), 1); }
    half4 FragDown(v2f_img i) : SV_Target { return half4(BoxSample(i.uv, 1), 1); }
    half4 FragUp(v2f_img i) : SV_Target { return half4(BoxSample(i.uv, 0.5), 1); }

    half4 FragFinal(v2f_img i) : SV_Target
    {
        half4 src = tex2D(_MainTex, i.uv);
        half3 c = src.rgb + tex2D(_BloomTex, i.uv).rgb * _BloomIntensity;
        c *= _Exposure;
        half luma = dot(c, half3(0.299, 0.587, 0.114));
        c = lerp(half3(luma, luma, luma), c, _Saturation);
        c = max(0, (c - 0.5) * _Contrast + 0.5);
        c *= _Tint.rgb;
        half top = max(c.r, max(c.g, c.b));
        if (top > _Shoulder)
        {
            half room = 1 - _Shoulder;
            half eased = _Shoulder + room * (1 - exp(-(top - _Shoulder) / (room * 1.1)));
            c *= eased / top;                                                  // keeps the colour
            c = lerp(c, half3(eased, eased, eased), saturate((top - 1.2) * 0.25)); // the very brightest still go white
        }
        float2 d = i.uv - 0.5;
        c *= saturate(1 - dot(d, d) * _Vignette);
        return half4(c, src.a);
    }
    ENDCG

    SubShader
    {
        Cull Off ZWrite Off ZTest Always

        Pass // 0: bright parts, half size
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment FragPrefilter
            ENDCG
        }

        Pass // 1: blur down
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment FragDown
            ENDCG
        }

        Pass // 2: blur up, added on
        {
            Blend One One
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment FragUp
            ENDCG
        }

        Pass // 3: combine and grade
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment FragFinal
            ENDCG
        }
    }
    Fallback Off
}
