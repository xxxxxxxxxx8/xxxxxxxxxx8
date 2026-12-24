"""The hunter, seen from behind."""
import math

from .clock import CUT_IN, DIVE, FOUND, TYPING, keyed, swinging
from .insects import stag
from .palette import *
from .pen import curve, fill, group, ink, lines

CLOTH, CLOTH_DARK, CLOTH_LIT, CLOTH_TEAL = '#211b4c', '#140f30', '#32296b', '#1d6d84'
MOONLIT, SKIN, SKIN_SHADE = '#8088f2', '#c795ac', '#84557c'


def lock(root, bend, tip, wide, dark=1):
    """A strand of hair, widest below its root and sharp at its tip: outline, shaded half and lit edge."""
    spine, one, two = [], [], []
    for s in (0, .22, .46, .72):
        x, y = ((1 - s) ** 2 * r + 2 * s * (1 - s) * b + s * s * t for r, b, t in zip(root, bend, tip))
        dx, dy = (2 * (1 - s) * (b - r) + 2 * s * (t - b) for r, b, t in zip(root, bend, tip))
        half = wide / 2 * (1 - s) ** .75 * (1 + .9 * s) / math.hypot(dx, dy)
        spine.append((x, y))
        one.append((x + dy * half, y - dx * half))
        two.append((x - dy * half, y + dx * half))
    end, (light, dim) = [(*tip, True)], (one, two) if dark > 0 else (two, one)

    def between(a, b, part):
        return [tuple(p * (1 - part) + q * part for p, q in zip(m, n)) for m, n in zip(a, b)]

    fold, inner = between(spine, dim, .15), between(light, spine, min(.5, 7 / wide))
    return (one + end + two[::-1],
            [(*fold[1], True)] + dim[2:] + end + fold[:1:-1],
            [(*light[1], True)] + light[2:] + end + inner[:1:-1])


BEHIND = [  # root, bend, tip, width, and which half is in shade
    ((652, 400), (632, 452), (580, 470), 46, -1), ((788, 396), (816, 446), (866, 448), 42, 1),
    ((652, 360), (600, 366), (566, 418), 50, -1), ((782, 350), (838, 352), (868, 398), 46, 1),
    ((656, 330), (598, 312), (554, 352), 54, -1), ((780, 320), (840, 296), (880, 342), 52, 1),
    ((676, 306), (616, 250), (560, 284), 60, -1), ((768, 304), (830, 240), (876, 276), 52, 1),
    ((742, 296), (776, 214), (840, 218), 54, 1), ((694, 298), (650, 206), (586, 214), 68, -1),
    ((724, 296), (752, 226), (764, 176), 42, 1), ((708, 296), (702, 212), (654, 172), 56, -1)]
NAPE = [
    ((664, 330), (650, 450), (596, 506), 58, -1), ((772, 330), (786, 440), (842, 492), 54, 1),
    ((690, 316), (674, 460), (632, 542), 60, -1), ((752, 316), (766, 450), (804, 524), 56, 1),
    ((736, 318), (736, 450), (764, 556), 48, 1), ((710, 312), (722, 460), (690, 560), 58, -1)]
STRAY = [((678, 300), (672, 262), (628, 244), 30, -1), ((752, 300), (766, 258), (806, 252), 28, 1), ((714, 296), (700, 262), (722, 224), 24, 1)]


def strands(locks):
    out = ''
    for strand in locks:
        whole, shade, edge = lock(*strand)
        out += fill(curve(whole), HAIR) + fill(curve(shade), HAIR_SHADE) + fill(curve(edge), TEAL_LIGHT if strand[-1] > 0 else HAIR_LIT)
    return out


def head():
    crown = '716,272 768,280 804,316 812,366 804,424 776,470 716,484 656,470 628,424 620,366 628,316 664,280'
    shine = ('650,330! 668,316 690,308 690,320 684,340! 676,326 664,326!', '700,306! 716,303 738,305 740,318 728,346! 722,326 710,322!',
             '752,308! 772,314 786,328 780,336 776,352! 768,334 756,326!')
    return group(strands(BEHIND), fill(curve(crown), HAIR), strands(NAPE), *(fill(curve(part), '#f1efff') for part in shine),
                 fill(curve('634,312 672,280 716,272 760,280 800,312! 762,294 716,288 670,294'), HAIR_DEEP), id='hair')


def phones():
    band = '614,372 616,312 654,268 716,258 778,268 814,312 818,370'
    return group(
        ink(curve(band, False), INK, 20), ink(curve('618,340 632,296 668,266 716,254', False), '#6a5fd0', 4),
        ink(curve('716,254 764,264 800,296 814,336', False), TEAL, 4),
        fill(curve('786,352! 808,346 816,398 810,450 786,444!'), NIGHT),
        fill(curve('804,342 836,346 854,374 857,418 842,448 808,454'), TEAL), fill(curve('804,342 832,348 849,376 852,418 838,446 806,454'), '#2a2158'),
        fill(curve('820,362 838,374 843,400 838,426 822,436 830,400'), '#40348a'), ink(curve('829,374 838,400 829,426', False), CRIMSON, 4.5),
        fill(curve('644,356! 624,350 618,400 624,450 644,444!'), NIGHT),
        fill(curve('626,344 598,350 586,378 586,420 598,446 624,454'), '#8f93f0'), fill(curve('627,346 602,352 590,380 590,420 602,446 625,453'), '#221b4b'), id='phones')


TORSO = '600,556 560,596 540,680 526,770 512,870! 922,870! 906,770 892,680 872,596 832,556'
LEFT_ARM = '590,574 536,590 494,622 468,676 446,734 424,784 426,822 456,842 498,832 528,784 548,722 566,650'
RIGHT_ARM = '842,574 896,590 938,622 966,674 986,722 1012,776 1012,818 980,840 938,830 906,784 886,722 868,650'
FOREARM = '930,746 978,722 1022,709 1056,708! 1069,732 1070,760! 1044,786 1010,812 966,826 934,800'


def body():
    """The back of the hoodie: the arms leave the shoulders, the elbows rest on the edge of the desk."""
    left_folds = '556,640! 545,704 520,766 490,826! 474,838! 500,772 530,712', '480,668! 458,728 438,780 438,812! 456,770 474,722'
    right_folds = '878,640! 889,704 914,766 942,828! 958,836! 934,772 904,712', '952,668! 974,722 996,772 1000,806! 978,770 960,722'
    creases = '566,700! 584,770 582,870! 530,870! 545,770', '868,712! 850,776 846,870! 902,870! 890,776', '612,676! 664,708 716,716 768,708 820,676! 776,722 716,736 656,722'
    return group(
        fill(curve(TORSO), CLOTH), *(fill(curve(crease), CLOTH_DARK) for crease in creases),
        fill(curve('640,742! 626,790 622,870! 600,870! 612,796'), CLOTH_LIT), fill(curve('800,740! 818,794 822,870! 846,870! 834,790'), CLOTH_LIT),
        fill(curve('846,770! 832,814 834,870! 846,870! 847,820'), CLOTH_TEAL),
        fill(curve(LEFT_ARM, at=(-4, -2)), MOONLIT), fill(curve(LEFT_ARM), CLOTH),
        fill(curve(left_folds[0]), CLOTH_DARK), fill(curve(left_folds[1]), CLOTH_LIT), id='back')


def hand():
    fingers = 'M1094 716Q1112 700 1122 713M1100 722Q1121 709 1130 722M1101 730Q1122 721 1130 735M1096 738Q1112 733 1120 745'
    return group(
        fill(curve('1064,716! 1082,706 1098,708 1108,722 1102,740 1086,748 1069,758!'), SKIN), ink('M1078 716Q1088 698 1104 700', SKIN, 9),
        ink(fingers, SKIN, 9), ink('M1101 727Q1120 716 1129 728M1100 735Q1118 728 1126 740', SKIN_SHADE, 1.7),
        ink('M1080 711Q1090 694 1104 696M1106 709Q1116 702 1123 711M1113 715Q1124 711 1130 719', TEAL_LIGHT, 2.4), id='hand')


def sleeve():
    return group(
        fill(curve(FOREARM, at=(3, -4)), TEAL), fill(curve(FOREARM), CLOTH_LIT),
        fill(curve('940,790! 990,772 1034,752 1068,742! 1070,760! 1044,786 1010,812 966,826'), CLOTH), fill(curve('990,738! 1016,744 1040,738! 1018,758 992,756'), CLOTH),
        fill(curve('1048,705! 1062,702! 1076,728 1077,762! 1062,768! 1062,736'), CLOTH), ink('M1053 706Q1067 732 1068 764M1058 704Q1072 730 1073 762', CLOTH_DARK, 1.8),
        ink('M1048 704L1063 701', TEAL, 4),
        fill(curve(RIGHT_ARM, at=(5, -2)), TEAL), fill(curve(RIGHT_ARM), CLOTH),
        fill(curve('878,640! 889,704 914,766 942,828! 958,836! 934,772 904,712'), CLOTH_DARK), fill(curve('952,668! 974,722 996,772 1000,806! 978,770 960,722'), CLOTH_LIT),
        fill(curve('944,752! 966,758 990,746! 972,768 952,768') + curve('958,782! 978,784 998,772! 984,792 966,794'), CLOTH_DARK), id='sleeve')


def hood():
    shape = '608,516 650,500 716,506 782,500 824,516 868,552 872,590 826,636 770,672 716,690 662,672 606,636 560,590 564,552'
    return group(
        fill(curve(shape, at=(4, -4)), TEAL), fill(curve(shape, at=(-3, -4)), MOONLIT), fill(curve(shape), CLOTH_LIT),
        fill(curve('618,520 716,532 814,520 806,556 716,574 626,556'), CLOTH_DARK),
        fill(curve('566,584! 610,612 660,640 716,650 772,640 822,612 866,584! 868,600 826,636 770,672 716,690 662,672 606,636 564,600'), CLOTH),
        fill(curve('640,580! 660,622 716,678! 690,620 668,588'), CLOTH), fill(curve('792,580! 772,622 716,678! 742,620 764,588'), CLOTH),
        fill(curve('870,592! 826,638 770,674 716,691! 772,664 822,626'), CLOTH_TEAL), id='hood')


def hunter(live):
    typing = nod = breath = ''
    if live:
        taps = {TYPING[0] + i * .12: '0 0' if i % 2 == 0 else f'{(i * 5) % 7 - 3} {-2 - i % 3}' for i in range(int((TYPING[1] - TYPING[0]) / .12))}
        typing = keyed('transform', taps | {TYPING[1]: '0 0'}, 'translate')
        breath = swinging('translate', ('0 0', '0 -3', '0 0'), 4)
        nod = keyed('transform', {at * .64: f'{1.5 * (at % 2)} 716 540' for at in range(5)} | {FOUND: '0 716 540', FOUND + .14: '-3 716 540', FOUND + .3: '-2 716 540',
                    CUT_IN - .5: '-2 716 540', CUT_IN - .2: '7 716 540', DIVE + .2: '7 716 540', DIVE + .5: '0 716 540'}, 'rotate')
    emblem = stag((716, 780), .6, CRIMSON, CRIMSON, CRIMSON, CLOTH)
    return group(breath, group(body(), emblem, id='torso'), group(typing, hand()), sleeve(), hood(),
                 group(nod, group(head(), phones(), strands(STRAY), id='hairdo'), id='head'), id='hunter')
