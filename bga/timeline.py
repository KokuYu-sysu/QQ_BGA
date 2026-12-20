"""Random-access choreography. Camera distance is the analytic integral of velocity."""
from math import sin, cos, pi, exp, tau
from . import BEAT, OFFSET

SEGMENTS = (0, 7.92, 17.57, 24.81, 38.07, 48.93, 58.58,
            63.40, 70.64, 89.93, 94.76, 123.70, 126.11)
FORMATIONS = ('tunnel', 'canyon', 'horizon', 'drift', 'aurora', 'vortex', 'sphere', 'monolith')
# velocity target, transition start/end (seconds). Negative values pull back.
SPEED = [(2,16.37,18), (9,18,22.4), (36,22.4,24.81),
         (4,31.92,32.28), (38,34.24,34.55), (23,37.5,38.07),
         (-4,47.72,48.25), (38,48.76,49.13), (60,54.85,55.45), (88,56.16,58.45),
         (.28,58.58,58.88), (-7,60.99,63.22), (58,63.22,63.6),
         (1.4,70,70.64), (9,80.29,81.5), (44,85.11,89.93),
         (1,89.93,90.18), (18,91,91.3), (0,94.1,94.25),
         (36,94.69,94.76), (46,94.76,103.8), (11,104.41,104.95),
         (33,111.64,114.05), (54,114.05,120.97), (-10,121.29,121.65),
         (0,122,122.8)]


def smooth(a, b, t):
    x = min(1., max(0., (t-a)/(b-a)))
    return x*x*(3.-2.*x)


def travel(t):
    z = v = prev = 0.
    for target, a, b in SPEED:
        if t <= a:
            break
        x = min(1., (t-a)/(b-a))
        dv = target - prev
        if a == 58.58:  # C1 exponential brake
            k = 6.
            e = exp(-k*x)
            # Cancel the residual slope at the end of the exponential.
            correction = .5*k*k*exp(-k)
            norm = 1-(1+k)*exp(-k)-correction
            f = (1-(1+k*x)*e-correction*x*x)/norm
            integral = (x + (x+2/k)*e-2/k-correction*x**3/3)/norm
        else:
            f = x*x*(3-2*x)
            integral = x**3*(1-.5*x)
        v += dv*f
        z += dv*((b-a)*integral + max(t-b, 0.))
        prev = target
    # Integrate a nonnegative (1+cos)^2 kick. Start and finish at half
    # beats with zero velocity and slope, retaining distance after braking.
    beats = (t-OFFSET)/BEAT
    if beats >= 191.5:
        z += .42*31
    elif beats > 160.5:
        phase = 2*pi*beats
        z += .42*(beats-160.5 + (4*sin(phase)/3 + sin(2*phase)/6)/(2*pi))
        v += .42/BEAT * (2/3)*(1+cos(phase))**2
    return z, v


def eval_timeline(t, audio_feat):
    def s(a,b):
        return smooth(a,b,t)

    def window(a,b,c,d):
        return s(a,b)*(1-s(c,d))

    def hit(at, width=.15):
        return exp(-((t-at)/width)**2)

    z, v = travel(t)
    kick, high, flux = (float(audio_feat[k]) for k in ('kick_pulse','high','flux'))
    beats = (t-OFFSET)/BEAT
    weights = dict.fromkeys(FORMATIONS, 0.)
    weights['tunnel'] = 1.
    for start, end, name in [(37.5,38.07,'canyon'), (48.5,49.05,'horizon'),
            (58.58,58.96,'drift'), (63.15,63.58,'tunnel'), (70,70.85,'aurora'),
            (85.11,86.65,'vortex'), (89.93,90.62,'tunnel'),
            (103.80,104.95,'sphere'), (113.54,114.26,'tunnel'), (121.29,122.15,'monolith')]:
        if t <= start:
            break
        u = s(start,end)
        for k in weights:
            weights[k] *= 1-u
        weights[name] += u

    airy = window(31.98,32.32,34.26,34.52)
    speedcore = window(63.28,63.55,70,70.64)
    final = window(94.74,95.2,121.29,122.45)
    surge = window(113.75,114.4,121.29,122.26)
    charge = window(60.99,63.36,63.4,63.68)
    crush = window(47.72,48.9,48.93,49.29)
    curtain = window(56.16,58.55,58.58,58.96)
    horizon_accel = window(54.96,56.16,58.58,58.96)
    lasers = window(35.85,36.02,40.35,40.62)
    canyon_walls = window(37.5,38.07,43.45,44.15)
    corridor = window(94.69,94.76,103.80,104.95)
    skyway = window(80.29,81.05,85.11,86.10)
    ascent = window(80.29,81.10,84.80,85.85)
    cross = window(94.25,94.29,94.70,94.76)
    portals = (91.14,92.35,93.55)
    breakthrough = sum(hit(p,.16) for p in portals)
    flash = sum(hit(p,w) for p,w in [(24.81,.145),(34.46,.09),(48.93,.12),
            (58.58,.11),(63.4,.15),(89.93,.10),(94.76,.11),(114.05,.11)])
    impact = hit(123.70,.075)
    flash += .42*impact
    snap = sum((-1)**i*s(63.4+i*4*BEAT-.042,63.4+i*4*BEAT+.045) for i in range(6))
    invert = float(any(abs(t-(63.4+i*4*BEAT)) < 1/120 for i in range(6)))
    split = s(17.57,22.4)
    shatter = s(22.40,24.81)
    crack = s(16.37,16.55)
    beam = window(22.4,22.57,24.81,25.28)
    shake = (split*(1-shatter)*(.4+flux)+surge*kick)*.008
    active = window(22.4,24.81,121.29,122.25)
    roll = (.279*sin(2.28*t+.2*sin(t*5))*weights['canyon']
            + .09*sin(t*1.5)*active + .5*pi*snap + pi*2*s(111.64,114.05))
    roll *= 1-.85*skyway
    yaw = .075*sin(t*1.4)*active*(1-weights['horizon']) + shake*sin(81*t)
    pitch = .043*cos(t*1.6)*active*(1-weights['horizon'])*(1-ascent) + .44*ascent + shake*cos(123*t)
    fov = 69 + active*(5.4*kick + 8*speedcore + 4*surge - 9*airy) + 9*crush - 8*split*(1-shatter)
    fov += 9*horizon_accel
    gate_density = ((weights['tunnel']*(1-window(89.93,90.1,94.25,94.76))+
                     weights['horizon'] + (.38+.55*s(111.64,113.6))*weights['sphere'])
                    * window(23.2,24.98,121.29,121.75)*(1-.7*airy))
    gate_density -= .08*corridor
    rotation_speed = .38+speedcore*1.45+surge*.61
    def ramp_area(a,b):
        u = min(1.,max(0.,(t-a)/(b-a)))
        return (b-a)*u**3*(1-.5*u)+max(t-b,0.)
    gate_angle = (.38*t + 1.45*(ramp_area(63.28,63.55)-ramp_area(70,70.64))
                  + .61*(ramp_area(113.75,114.4)-ramp_area(121.29,122.26)))
    # Integrate the cubic speed curve and retain terminal velocity through breakup.
    span = 47.72-45.80
    u = min(1.,max(0.,(t-45.80)/span))
    radar_speed = u*u*(1.4-.4*u)
    radar_area = span*u**3*(1.4/3-.1*u) + max(t-47.72,0.)
    radar_angle = tau*beats/8 + 24*radar_area
    prism_angle = 2*t + 13*ramp_area(87.,89.93)
    prism_vib = window(86.85,87.15,89.93,90.05)
    # Integrate changes in subdivision rate without rephasing at the edits.
    sub_phase = 2*beats + (2*max(t-87.52,0.) + 4*max(t-88.73,0.) + 4*max(t-89.45,0.))/BEAT
    mid = float(audio_feat['mid'])
    prism_pulse = exp(-5*(sub_phase % 1))*(.68+.20*flux+.12*mid)
    ribbons = window(63.40,63.55,70,70.64)*(.78+.5*high)
    shock = flash + .65*breakthrough + kick*active*(1-.85*weights['aurora'])
    return dict(t=t, beats=beats, cam_z=z, vz=v, roll=roll, pitch=pitch, yaw=yaw, fov=fov,
        **weights, kick=kick, treble=high, flux=flux, bass=float(audio_feat['sub']),
        mid=mid, bars=audio_feat['spec_bars'],
        gate_density=gate_density, rotation_speed=rotation_speed, gate_angle=gate_angle, ribbons=ribbons,
        beam=beam, shock=shock, flash=flash, invert=invert, breakthrough=breakthrough,
        crack=crack, split=split, shatter=shatter, terminal=1-s(24.42,25.0),
        ca=(.0007+.0029*kick)*active+.001*beam,
        bloom=(.32+.20*kick+.38*beam+.23*flash+.12*surge)*(1-.48*impact),
        crosshair=cross, signoff=window(124.3,124.61,125.59,126.10),
        space=window(16.37,16.55,123.7,124.46)*(1-cross),
        airy=airy, speedcore=speedcore, finale=final, surge=surge, crush=crush,
        charge=charge, curtain=curtain, skyway=skyway, disperse=s(123.70,124.52),
        lasers=lasers, canyon_walls=canyon_walls, corridor=corridor, horizon_accel=horizon_accel,
        radar=window(44.10,44.31,48.55,48.90), radar_caption=window(44.10,44.31,47.45,47.70),
        radar_angle=radar_angle, radar_speed=radar_speed, radar_shatter=s(47.55,48.85),
        prism=window(83.,84.35,89.93,90.07), fracture=window(89.93,90,90.92,91.14),
        prism_angle=prism_angle, prism_vib=prism_vib, prism_pulse=prism_pulse, sub_phase=sub_phase,
        glitch=s(12.75,12.86)*(.15+.85*flux), lock=s(6.72,7.92))
