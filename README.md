# Translator de pseudocod în C++
Un translator scris în Python care convertește automat pseudocod de tip BAC în cod C++ valid.

---

## Proiectul suportă:

- sintaxă de pseudocod în limba română
- detectarea blocurilor pe baza indentării
- pseudocod cu caractere grafice (│ ┌ └ ■)
- declararea automată a variabilelor și inferența tipurilor
- traducerea instrucțiunilor și expresiilor în C++

---

## Instalare:

```bash
git clone https://github.com/sao2004/pseudocod-in-cpp
cd pseudocod-to-cpp
```

---

## Utilizare:

### Traducerea unui fișier

```bash
python translator.py <input_file>
```

### Salvarea rezultatului într-un fișier

```bash
python translator.py <input_file> <output_file>
```

---

## Sfaturi de utilizare

### Varianta 1 - Fișier `.txt`
Poți salva rezultatul într-un fișier `.txt`:

```bash
python translator.py cerinta.txt rezultat.txt
```
Apoi copiezi conținutul din `rezultat.txt` în CodeBlocks/OnlineGDB pentru a-l compila și a-l executa.

---

### Varianta 2 - Fișier `.cpp`
Poți genera direct un fișier C++:

```bash
python translator.py cerinta.txt out.cpp
```

Compilare:

```bash
g++ out.cpp -o out
```

Rulare:

```bash
./out
```
