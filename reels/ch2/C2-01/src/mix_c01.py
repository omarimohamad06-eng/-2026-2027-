# C2-01 mix: podcast voice + lo-fi bed (ducked) + sound effects, using the recovered mix.py
import sys, json
sys.path.insert(0, '/tmp/claude-0/s/656133599855/scratchpad/shim'); sys.path.insert(0, '/tmp/claude-0/s/656133599855/scratchpad/old/audio')
import mix
PAN = [(i, 's', .02, 'pan', .5) for i in range(1, 7)]
mix.CUES['c01'] = PAN + [
 (0, 's', .1, 'up', .45),                                    # he slides in
 (0, 's', .9, 'pop', .7), (0, 's', 1.6, 'pop', .6), (0, 's', 1.8, 'pop', .6), (0, 's', 2.0, 'pop', .6),
 (0, 'e', .45, 'down', .4),                                  # he leaves
 (1, 'f', .1, 'popl', .7), (1, 'f', .3, 'pop', .6), (1, 'f', .5, 'pop', .6), (1, 'f', .7, 'click', .6),
 (2, 'f', .12, 'popl', .7), (2, 'f', .34, 'pop', .6), (2, 'f', .46, 'pop', .6), (2, 'f', .58, 'pop', .6), (2, 'f', .7, 'pop', .6), (2, 'f', .86, 'ding', .55),
 (3, 's', .3, 'up', .45), (3, 'f', .1, 'popl', .7), (3, 'f', .3, 'click', .6), (3, 'f', .45, 'whoosh', .45), (3, 'f', .8, 'sparkle', .55), (3, 'e', .5, 'down', .4),
 (4, 'f', .15, 'pop', .7), (4, 'f', .45, 'pop', .7), (4, 'f', .75, 'chime', .45),
 (5, 's', .3, 'up', .45), (5, 'f', .15, 'click', .55), (5, 'f', .35, 'click', .55), (5, 'f', .62, 'ding', .6), (5, 'f', .72, 'sparkle', .5),
 (6, 's', .25, 'up', .45), (6, 's', 1.2, 'popl', .7), (6, 'e', 1.4, 'confetti', .75)]
d = json.load(open(sys.argv[2]))['durs']
print(mix.mix('c01', sys.argv[1], d, sys.argv[3]))
