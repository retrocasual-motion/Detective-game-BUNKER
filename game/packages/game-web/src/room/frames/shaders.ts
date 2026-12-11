/**
 * Шейдеры кадров комнаты — перенос из лёгкой страницы демо (`design/props-web/desk-demo/lite.html`,
 * материалы FIN и WR). Числа плёнки, весов и порогов — оттуда, без изменений: вид принят автором.
 */

export const QUAD_VS = /* glsl */ `varying vec2 vUv;
void main(){ vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }`;

/**
 * Итоговый кадр. uMode: 0 — кадр стола как фотография; 1 — у доски (весь кадр даёт плита); 2 — переход
 * (два соседних опорных кадра, уже сдвинутых под нынешнюю камеру); 3 — у телефона (последний кадр
 * подлёта как фотография). uOut: 0 — весь кадр, непрозрачный; 1 — только то, что стоит перед стеной
 * (ложится поверх листов доски).
 */
export const FIN_FS = /* glsl */ `uniform sampler2D tR0; uniform sampler2D tR1; uniform sampler2D tP0; uniform sampler2D tP1;
uniform sampler2D tWA; uniform sampler2D tWB; uniform sampler2D tMk; uniform sampler2D tL0; uniform sampler2D tL1; uniform vec4 uLr[ 3 ]; uniform vec4 uLa[ 3 ]; uniform vec3 uLk; uniform vec2 uFS; uniform sampler2D tE0; uniform sampler2D tE1;
uniform float uMode; uniform float uF; uniform float uHide; uniform float uLamp; uniform float uPx; uniform float uOut;
uniform vec2 uPl; uniform mat4 uIPV; uniform vec3 uEye; uniform float uPlZ; uniform mat4 uPlVP;
uniform vec4 uFr; uniform vec2 uBc; uniform vec3 uBd;
uniform sampler2D tCk; uniform vec4 uCkB; uniform vec4 uCkS; uniform float uCkK;
varying vec2 vUv;
float rkH( vec2 p ){ return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float rkN( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( rkH( i ), rkH( i + vec2( 1.0, 0.0 ) ), f.x ), mix( rkH( i + vec2( 0.0, 1.0 ) ), rkH( i + vec2( 1.0, 1.0 ) ), f.x ), f.y ); }
float h( vec2 p ){ vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
void main(){
  vec2 uv = vUv * uFr.xy + uFr.zw;      // кадр в окне — как фотография
  bool off = uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0;
  vec3 c = vec3( 0.0 ); float mk = 0.0, tr = 1.0;      // mk — что стоит перед стеной: там листы доски не видны
  if ( uMode > 2.5 ) { c = mix( texture2D( tE1, uv ).rgb, texture2D( tE0, uv ).rgb, uLamp ); mk = 1.0; if ( off ) c = vec3( 0.0 ); }
  else if ( uMode > 1.5 ) { vec4 a = texture2D( tWA, vUv ), b = texture2D( tWB, vUv );      // растянутым участкам сетки доверия меньше
    float ha = step( 0.505, a.a ), hb = step( 0.505, b.a ), wa = step( 0.01, a.a ) * mix( 0.04, 1.0, ha ) * ( 1.001 - uF ), wb = step( 0.01, b.a ) * mix( 0.04, 1.0, hb ) * ( uF + 0.001 ), ws = max( wa + wb, 1e-5 );
    c = ( a.rgb * wa + b.rgb * wb ) / ws; mk = ( ( a.a - 0.02 - 0.5 * ha ) * wa + ( b.a - 0.02 - 0.5 * hb ) * wb ) / ( 0.47 * ws ); tr = max( ha, hb ); }
  else if ( uMode < 0.5 ) { vec3 c0 = texture2D( tR0, uv, -0.5 ).rgb, c1 = texture2D( tR1, uv, -0.5 ).rgb; mk = texture2D( tMk, uv ).r;
    if ( uLk.x + uLk.y + uLk.z > 0.5 ) {      // живые части: ячейки кадра, собранные с участками; к краю ячейки сходят на нет — там они равны кадру
      for ( int i = 0; i < 3; i++ ) { vec4 rr = uLr[ i ], aa = uLa[ i ]; float on = i == 0 ? uLk.x : i == 1 ? uLk.y : uLk.z;
        vec2 au = uv * aa.xy + aa.zw, e = min( uv - rr.xy, rr.zw - uv ) * uFS;
        vec4 l0 = texture2D( tL0, au, -0.5 ), l1 = texture2D( tL1, au, -0.5 );
        float w = on * smoothstep( 8.0, 24.0, min( e.x, e.y ) );
        float d = mix( l1.a, l0.a, uLamp );      // поправка маски «перед стеной»: 0,5 — как в кадре; меньше — цепочки тут больше нет; больше — она теперь тут
        c0 = mix( c0, l0.rgb, w ); c1 = mix( c1, l1.rgb, w ); mk = mix( mk, max( mk * clamp( d * 1.992, 0.0, 1.0 ), clamp( ( d - 0.502 ) * 2.008, 0.0, 1.0 ) ), w ); } }
    c = mix( c1, c0, uLamp ); if ( off ) { c = vec3( 0.0 ); mk = 1.0; } }
  if ( uHide > 0.0 || uPl.x + uPl.y > 0.0 ) {      // плита доски: луч взгляда → точка стены → точка плиты
    vec4 q = uIPV * vec4( vUv * 2.0 - 1.0, 1.0, 1.0 ); vec3 d = q.xyz / q.w - uEye; float t = ( uPlZ - uEye.z ) / d.z;
    vec3 pw = uEye + d * t; pw.xy = uBc + ( pw.xy - uBc ) * uBd.x + uBd.yz;      // пробка идёт за листами: камера доски
    vec4 pc = uPlVP * vec4( pw, 1.0 ); vec2 pu = pc.xy / pc.w * 0.5 + 0.5, pe = min( pu, 1.0 - pu );
    float w = max( uHide, ( 1.0 - clamp( mk, 0.0, 1.0 ) ) * mix( uPl.x, max( uPl.x, uPl.y ), 1.0 - tr ) ) * step( 0.0, t ) * smoothstep( 0.0, 0.003, min( pe.x, pe.y ) );
    vec3 pl = mix( texture2D( tP1, pu ).rgb, texture2D( tP0, pu ).rgb, uLamp );
    if ( uCkK > 0.0 ) { vec2 rk = pw.xy, rq = uCkB.zw - abs( rk - uCkB.xy );      // пробка вблизи: плита даёт около 2 точек на мм, поверх — резкая фактура
      float rin = smoothstep( 0.0, 0.002, min( rq.x, rq.y ) ), rkm = smoothstep( 0.35, 0.65, rkN( rk * 9.0 ) );
      vec3 rkd = mix( texture2D( tCk, rk * uCkS.xy ).rgb, texture2D( tCk, rk.yx * uCkS.zw + vec2( 0.37, 0.61 ) ).rgb, rkm ) / vec3( 0.7890, 0.5838, 0.4051 );
      pl *= mix( vec3( 1.0 ), rkd, uCkK * rin ); }
    c = mix( c, pl, w ); mk *= 1.0 - w; }      // вещи тают — листы за ними открываются
  // плёнка: затемнение углов, насыщенность, зерно (сильнее в средних тонах)
  vec2 q = vUv - vec2( 0.5, 0.44 ); q.y *= q.y > 0.0 ? 0.6 : 1.0; c *= mix( 1.0, smoothstep( 0.95, 0.22, length( q * vec2( 1.0, 1.1 ) ) ), 0.6 );
  vec2 p = floor( gl_FragCoord.xy / uPx ); float g = h( p ) + h( p + 31.7 ) - 1.0, l = dot( c, vec3( 0.299, 0.587, 0.114 ) );
  c = mix( vec3( l ), c, 1.14 ); c += g * 0.012 * ( 0.3 + 0.7 * ( 1.0 - abs( 2.0 * l - 1.0 ) ) );
  c = max( c, 0.0 );
  if ( uOut > 0.5 ) { float a = clamp( mk, 0.0, 1.0 ); gl_FragColor = vec4( c * a, a ); }
  else gl_FragColor = vec4( c, 1.0 ); }`;

/**
 * Опорный кадр, сдвинутый под нынешнюю камеру: сетка ставит каждую точку кадра на её место в комнате
 * (по глубине), и на неё смотрит камера. На пути к доске всё, что стоит на столе (z > uWx.x), уходит
 * навстречу камере на uWx.y. В четвёртом числе: участок закрыт кадром (0,02), маска «перед стеной»
 * (до 0,47) и доверие (0,5).
 */
export const WARP_VS = /* glsl */ `uniform sampler2D tD; uniform mat4 uSW; uniform vec4 uSP; uniform vec2 uDZ; uniform vec2 uG; uniform mat4 uVP; uniform vec2 uWx; uniform float uD16;
varying vec2 vUv; varying float vC;
void main(){ vUv = uv; vec4 d = texture2D( tD, ( uv * uG + 0.5 ) / ( uG + 1.0 ) );
  float z = 1.0 / ( uDZ.x + uDZ.y * mix( d.r, ( d.r * 65280.0 + d.g * 255.0 ) / 65535.0, uD16 ) );
  vec2 n = uv * 2.0 - 1.0; vC = d.b;
  vec4 w = uSW * vec4( ( n.x + uSP.z ) * z / uSP.x, ( n.y + uSP.w ) * z / uSP.y, -z, 1.0 ); if ( w.z > uWx.x ) w.z += uWx.y; gl_Position = uVP * w; }`;

export const WARP_FS = /* glsl */ `uniform sampler2D tC; uniform sampler2D tC2; uniform sampler2D tM; uniform float uSrc; uniform float uLamp;
varying vec2 vUv; varying float vC;
void main(){ vec3 c = uSrc > 1.5 ? texture2D( tC, vUv ).rgb : mix( texture2D( tC2, vUv ).rgb, texture2D( tC, vUv ).rgb, uLamp );
  gl_FragColor = vec4( c, 0.02 + 0.47 * texture2D( tM, vUv ).r + ( vC < 0.2 ? 0.5 : 0.0 ) ); }`;
