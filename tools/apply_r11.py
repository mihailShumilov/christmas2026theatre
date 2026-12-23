"""23.12 правки режиссёра (r11): паузы 56→57 −0,75; 148→149 +7; 150→151 +5; 222→224 −1; убраны щелчки фонарика и звук звезды."""
import csv, json
D = {57: -0.75, 149: 7.0, 151: 5.0, 224: -1.0}
rows = list(csv.DictReader(open('timeline.csv')))
assert abs(float(rows[56]['start']) - 547.905) < 1e-3, 'уже применено?'
cum = 0; shift = {}
for r in rows:
    cum += D.get(int(r['n']), 0); shift[r['n']] = cum
    r['start'] = f"{float(r['start']) + cum:.3f}"
w = csv.DictWriter(open('timeline.csv', 'w', newline=''), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
F = json.load(open('fx2.json'))
drop = {'17_flashlight', '18_flashlight_echo', '51_star_tree'}
gone = [c for c in F['sfx'] if c['id'] in drop]; assert len(gone) == 3
F['removed_by_user'] += gone; F['sfx'] = [c for c in F['sfx'] if c['id'] not in drop]
json.dump(F, open('fx2.json', 'w'), ensure_ascii=False, indent=2)
json.dump(shift, open('out/r11_shift.json', 'w'))
