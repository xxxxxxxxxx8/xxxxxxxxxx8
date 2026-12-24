"""The face of the hunter, close up."""
from .hunter import lock, strands
from .insects import stag
from .palette import *
from .pen import curve, fill, group, ink, oval, tag

SKIN, SKIN_LIT, SKIN_DIM, SKIN_DEEP, LINE = '#dba3b4', '#ffe0d6', '#a3689c', '#6d3f7f', '#2a1038'
WHITE, WHITE_DIM = '#fbf6ff', '#a99ad6'
IRIS, IRIS_TOP, IRIS_LOW = '#f39a1f', '#7c2f12', '#ffdc6b'

FACE = '470,180! 1130,180! 1146,300 1136,384 1112,440 1126,500 1112,566 1060,650 980,740 900,800! 700,800! 580,700 500,560 470,420'


def eye(outline, iris, wide, high, lid, lower, name):
    x, y = iris
    clip = tag('clipPath', tag('path', d=curve(outline)), id=name)
    ball = group(
        fill(curve(outline), WHITE),
        fill(oval(x, y, wide, high), IRIS_TOP), fill(oval(x, y + 5, wide - 7, high - 9), IRIS),
        fill(oval(x, y + high * .46, wide * .70, high * .42), IRIS_LOW),
        fill(oval(x, y + 2, wide * .42, high * .50), LINE),
        fill(curve(outline, at=(0, -52)), '#3a1640', opacity=.5),
        clip_path=f'url(#{name})')
    shine = fill(oval(x - wide * .36, y - high * .34, wide * .27, high * .20), '#ffffff') + fill(oval(x + wide * .42, y + high * .44, wide * .13, high * .10), '#ffffff')
    return clip + ball + stag((x + wide * .02, y + high * .06), wide / 230, TEAL_LIGHT, TEAL_LIGHT, TEAL_LIGHT, TEAL_DEEP) + shine \
        + fill(curve(lower), SKIN_DEEP) + fill(curve(lid), LINE)


def eyes():
    near = eye('808,478! 770,446 712,422 648,414 596,426 572,448! 594,486 646,511 716,513 772,500', (692, 458), 58, 70,
               '820,488! 776,434 712,402 644,392 584,408 530,398! 550,426 568,458! 598,436 650,425 714,433 772,458', '604,502! 650,523 716,525 766,511! 716,532 648,531', 'near')
    far = eye('930,478! 954,446 998,422 1046,415 1080,429 1096,450! 1080,486 1042,507 990,509 950,498', (1012, 458), 43, 68,
              '918,488! 946,434 994,402 1048,394 1094,410 1130,402! 1112,432 1100,460! 1078,440 1044,426 998,433 952,458', '956,508! 992,519 1042,517 1074,501! 1044,526 992,528', 'far')
    return near + far


def brows():
    return ink(curve('606,386 650,374 716,384 768,410', False) + curve('958,410 1000,384 1048,376 1084,386', False), SKIN_DEEP, 3.5) \
        + fill(curve('810,414! 802,378 704,340 616,326 530,356! 618,350 704,368 794,418'), HAIR_DEEP) \
        + fill(curve('926,414! 934,378 1000,340 1064,328 1126,358! 1062,350 1004,366 942,418'), HAIR_DEEP)


BANGS = [  # root, bend, tip, width, and which half is in shade
    ((500, 120), (464, 330), (540, 566), 110, -1), ((1150, 120), (1196, 300), (1146, 530), 104, 1),
    ((1086, 100), (1130, 260), (1100, 412), 110, 1), ((1030, 90), (1060, 240), (1052, 344), 70, 1), ((590, 90), (548, 280), (612, 446), 120, -1),
    ((970, 80), (1012, 260), (978, 392), 120, 1), ((650, 90), (640, 240), (668, 350), 80, -1), ((716, 80), (668, 270), (728, 412), 120, -1),
    ((800, 70), (770, 230), (796, 344), 80, -1), ((850, 60), (806, 300), (880, 512), 140, -1), ((910, 80), (936, 250), (930, 372), 80, 1)]
SIDES = [
    ((420, 60), (300, 240), (130, 262), 190, -1), ((400, 160), (270, 380), (120, 420), 150, -1), ((410, 260), (290, 470), (170, 520), 120, -1), ((420, 330), (330, 580), (230, 690), 160, -1),
    ((1200, 60), (1330, 170), (1470, 180), 170, 1), ((1210, 160), (1330, 300), (1450, 330), 140, 1), ((1200, 250), (1320, 420), (1420, 470), 110, 1), ((1180, 280), (1270, 500), (1330, 640), 130, 1)]


def phones():
    return group(fill(oval(392, 470, 100, 168), NIGHT), fill(oval(376, 470, 92, 160), '#2a2158'), fill(oval(366, 470, 70, 130), '#40348a'),
                 ink(oval(366, 470, 46, 96), CRIMSON, 13), fill(oval(366, 470, 28, 70), '#241b50'))


def skin():
    shadow = ''.join(curve(lock(root, bend, tip, wide + 30, side)[0], at=(16, 34)) for root, bend, tip, wide, side in BANGS)
    return tag('clipPath', tag('path', d=curve(FACE)), id='skin') + fill(curve(FACE), SKIN) + group(
        fill(shadow, SKIN_DIM), fill(curve('440,180! 600,180! 610,420 600,560 680,800! 440,800!'), SKIN_DIM),
        fill(curve('1160,180! 1126,300 1120,384 1098,440 1112,500 1098,566 1046,650 966,740! 1160,800!'), TEAL_LIGHT), clip_path='url(#skin)') \
        + fill(curve('880,470! 900,520 926,572 918,590 896,596! 908,576 896,540'), SKIN_DIM) + fill(curve('868,598! 890,604 908,600! 892,612'), SKIN_DEEP)
