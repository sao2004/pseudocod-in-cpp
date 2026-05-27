import re

def preproceseaza_pseudocod(text):
    linii_out = []
    for linie in text.split('\n'):
        if not linie.strip():
            continue
        i = 0
        while i < len(linie) and linie[i] in '┌│└■ ':
            i += 1
        continut = linie[i:].strip()
        if not continut:
            continue
        nivel = sum(1 for c in linie[:i] if c == '│')
        linii_out.append('    ' * nivel + continut)
    return '\n'.join(linii_out) + '\n'


def traduce_pseudocod_in_cpp(text_pseudocod):
    linii = []
    for linie in text_pseudocod.split('\n'):
        if not linie.strip():
            continue
        ind  = len(linie) - len(linie.lstrip())
        text = linie.strip()
        if ';' in text and not re.match(
            r'^(scrie|citeşte|citeste|daca|dacă|cat|cât|pentru|repeta|repetă|altfel)', text
        ):
            for sl in text.split(';'):
                if sl.strip():
                    linii.append((ind, sl.strip()))
        else:
            linii.append((ind, text))

    expandat = []
    for (ind, text) in linii:
        m_d = re.match(r'^(dacă|daca)\s+(.+?)\s+atunci\s+(.+)$', text)
        m_a = re.match(r'^altfel\s+(.+)$', text)
        if m_d:
            expandat.append((ind,     f"{m_d.group(1)} {m_d.group(2).strip()} atunci"))
            expandat.append((ind + 4, m_d.group(3).strip()))
        elif m_a:
            expandat.append((ind,     "altfel"))
            expandat.append((ind + 4, m_a.group(1).strip()))
        else:
            expandat.append((ind, text))

    stiva = []
    cod   = []
    do_ph = []

    def norm_cond(s):
        for src, dst in [('and','&&'),('AND','&&'),('or','||'),('OR','||'),
                         ('not','!'),('NOT','!'),('div','/'),('DIV','/'),
                         ('mod','%'),('MOD','%')]:
            s = re.sub(rf'\b{src}\b', dst, s)
        s = s.replace('≠','!=').replace('<>','!=').replace('≤','<=').replace('≥','>=')
        s = re.sub(r'(?<![<>!=])=(?!=)', '==', s)
        return s.strip()

    def norm_expr(s):
        for src, dst in [('and','&&'),('AND','&&'),('or','||'),('OR','||'),
                         ('not','!'),('NOT','!'),('div','/'),('DIV','/'),
                         ('mod','%'),('MOD','%')]:
            s = re.sub(rf'\b{src}\b', dst, s)
        s = s.replace('≠','!=').replace('<>','!=').replace('≤','<=').replace('≥','>=')
        s = s.replace('<-','=')

        s = re.sub(r'\[([^\]]+)\]', r'(\1)', s)
        return s.strip()

    def inchide_top():
        top = stiva.pop()
        if top['tip'] == 'do':
            do_ph.append(len(cod))
            cod.append('__DO__')
        else:
            cod.append(' ' * top['ind'] + '}')

    def inchide_pentru_linie(ind_curent, este_altfel=False):
        while stiva:
            top = stiva[-1]
            if top['ind'] >= ind_curent:
                if este_altfel and top['ind'] == ind_curent and top['tip'] == 'if':
                    break
                inchide_top()
            else:
                break

    expandat.append((-1, '__SENTINEL__'))

    for (ind, text) in expandat:
        if text == '__SENTINEL__':
            while stiva:
                inchide_top()
            break

        este_altfel = (text == 'altfel')
        inchide_pentru_linie(ind, este_altfel=este_altfel)

        pref = ' ' * ind

        if este_altfel:
            if stiva and stiva[-1]['ind'] == ind and stiva[-1]['tip'] == 'if':
                stiva.pop()
            cod.append(pref + '} else {')
            stiva.append({'ind': ind, 'tip': 'else'})

        elif re.match(r'^(citeşte|citeste)\s+', text):
            vs = re.sub(r'^(citeşte|citeste)\s+', '', text)
            cod.append(pref + "cin >> " + " >> ".join(v.strip() for v in vs.split(",")) + ";")

        elif re.match(r'^scrie\s', text):
            vs = re.sub(r'^scrie\s+', '', text)
            parts = [v.strip() for v in vs.split(",")]
            cod.append(pref + "cout << " + ' << " " << '.join(parts) + " << endl;")

        elif re.match(r'^(dacă|daca)\s+', text):
            m = re.match(r'^(dacă|daca)\s+(.+?)(\s+atunci)?$', text)
            cond = norm_cond(m.group(2))
            cod.append(pref + f"if ({cond}) {{")
            stiva.append({'ind': ind, 'tip': 'if'})

        elif re.match(r'^(cât timp|cat timp)\s+', text):
            m = re.match(r'^(cât timp|cat timp)\s+(.+?)\s+(execută|executa)$', text)
            if m:
                cond = norm_cond(m.group(2))
                cod.append(pref + f"while ({cond}) {{")
                stiva.append({'ind': ind, 'tip': 'while'})

        elif re.match(r'^pentru\s+\w+\s*<-', text):
            m = re.match(
                r'^pentru\s+(\w+)\s*<-\s*([^,]+),\s*([^,\s]+)(?:\s*,\s*([^,\s]+))?\s+(execută|executa)$',
                text
            )
            if m:
                var, start, stop = m.group(1), norm_expr(m.group(2).strip()), norm_expr(m.group(3).strip())
                pas = m.group(4)
                if pas is None:
                    cpp = f"for ({var} = {start}; {var} <= {stop}; {var}++) {{"
                else:
                    pas_norm = norm_expr(pas.strip())
                    try:
                        pas_val = float(pas_norm)
                        if pas_val < 0:
                            cpp = f"for ({var} = {start}; {var} >= {stop}; {var} += {pas_norm}) {{"
                        else:
                            cpp = f"for ({var} = {start}; {var} <= {stop}; {var} += {pas_norm}) {{"
                    except ValueError:
                        cpp = f"for ({var} = {start}; {var} <= {stop}; {var} += {pas_norm}) {{"
                cod.append(pref + cpp)
                stiva.append({'ind': ind, 'tip': 'for'})

        elif re.match(r'^(repetă|repeta)$', text):
            cod.append(pref + "do {")
            stiva.append({'ind': ind, 'tip': 'do'})

        elif re.match(r'^(până când|pana cand)\s+', text):
            m = re.match(r'^(până când|pana cand)\s+(.+)$', text)
            cond = norm_cond(m.group(2))
            if do_ph:
                idx = do_ph.pop()
                cod[idx] = pref + f"}} while (!({cond}));"

        elif re.match(r'^(sfârşit|sfarsit)$', text):
            pass

        else:
            cpp = norm_expr(text)
            if cpp and not cpp.endswith(';'):
                cpp += ";"
            cod.append(pref + cpp)

    toate_variabilele = set()
    tip_var = {}

    cod_total = "\n".join(cod)

    for m in re.finditer(r'cin\s*>>((?:\s*>>\s*\w+|\s+\w+)+)', cod_total):
        for var in re.findall(r'\b([a-zA-Z_]\w*)\b', m.group(1)):
            toate_variabilele.add(var)

    for m in re.finditer(r'\b([a-zA-Z_]\w*)\s*(?:\[[\w\+\-\*/ ]+\])?\s*=(?!=)', cod_total):
        toate_variabilele.add(m.group(1))

    for m in re.finditer(r'for\s*\(\s*([a-zA-Z_]\w*)\s*=', cod_total):
        toate_variabilele.add(m.group(1))

    for m in re.finditer(r'cout\s*<<\s*([a-zA-Z_]\w*)\s*<<', cod_total):
        toate_variabilele.add(m.group(1))

    cuvinte_cheie = {
        'int','double','float','string','char','bool','long','short',
        'unsigned','void','return','if','else','while','for','do',
        'cin','cout','endl','true','false','include','using','namespace','std'
    }
    toate_variabilele -= cuvinte_cheie

    for var in toate_variabilele:
        pattern_atrib = rf'\b{re.escape(var)}\s*=\s*([^;{{}}]+)'
        valori = re.findall(pattern_atrib, cod_total)
        tip = 'int'
        for val in valori:
            val = val.strip()
            if re.match(r'^-?\d+\.\d+$', val):
                tip = 'double'
                break
            if val.startswith('"'):
                tip = 'string'
                break
            if val.startswith("'"):
                tip = 'char'
                break
        tip_var[var] = tip

    grupuri = {}
    for var in sorted(toate_variabilele):
        t = tip_var.get(var, 'int')
        grupuri.setdefault(t, []).append(var)

    declaratii = []
    for tip in ['int', 'double', 'char', 'string']:
        if tip in grupuri:
            declaratii.append(f"    {tip} {', '.join(grupuri[tip])};")

    includes = ["#include <iostream>"]
    if 'string' in grupuri:
        includes.append("#include <string>")

    out = includes + [
        "using namespace std;",
        "",
        "int main() {",
    ]
    out += declaratii
    if declaratii:
        out.append("")

    for linie in cod:
        out.append("    " + linie if linie.strip() else "")
    out.append("    return 0;")
    out.append("}")
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    import os
    if len(sys.argv) >= 2:
        fisier_in = sys.argv[1]
        if not os.path.exists(fisier_in):
            print(f"Eroare: fișierul '{fisier_in}' nu există.")
            sys.exit(1)

        with open(fisier_in, 'r', encoding='utf-8') as f:
            raw = f.read()

        if any(c in raw for c in '│┌└■'):
            pseudo = preproceseaza_pseudocod(raw)
        else:
            pseudo = raw

        cpp = traduce_pseudocod_in_cpp(pseudo)

        if len(sys.argv) >= 3:
            fisier_out = sys.argv[2]
            with open(fisier_out, 'w', encoding='utf-8') as f:
                f.write(cpp)
            print(f"Salvat în '{fisier_out}'.")
        else:
            print(cpp)
        sys.exit(0)
