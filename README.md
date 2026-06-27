# Laporan Tugas: Simulasi Tahapan Kompilasi untuk Perulangan `while`

## 1. Pilihan Konstruksi
Saya memilih perulangan **`while`** karena konstruksi ini:
- Memiliki bentuk sintaks yang jelas dan sesuai format tugas: `while ( kondisi ) { statement }`.
- Umumnya digunakan untuk *looping* berbasis kondisi (kontrol aliran), sehingga cocok untuk menilai kemampuan kompilator dalam menghasilkan **label** dan **goto**.
- Menghasilkan pola kontrol aliran yang tegas untuk dipetakan ke TAC, yaitu:
  - label awal pengecekan kondisi,
  - branch berdasarkan kondisi (true -> eksekusi body, false -> keluar loop),
  - label akhir loop.

## 2. Pattern (Pola Sintaks) dengan BNF Sederhana
Berikut aturan Backus-Naur Form (BNF) sederhana yang digunakan pada implementasi:

```bnf
<program>       ::= <while_stmt>

<while_stmt>   ::= "while" "(" <condition> ")" "{" <stmt_list> "}"

<stmt_list>     ::= { <assignment_stmt> }

<assignment_stmt> ::= <ident> "=" <expr> ";"

<condition>     ::= <relational_atom> { ("&&" | "||") <relational_atom> }

<relational_atom> ::= <expr> <relop> <expr>

<relop>         ::= "<" | ">" | "<=" | ">=" | "==" | "!="

<expr>          ::= <term> { ("+" | "-") <term> }

<term>          ::= <factor> { ("*" | "/") <factor> }

<factor>        ::= <ident> | <number> | "(" <expr> ")"

<ident>         ::= <letter> { <letter> | <digit> | "_" }

<number>        ::= <digit> { <digit> }
```

## 3. Implementasi Program (Modular)
Refactoring dilakukan sehingga tiap tahap kompilasi dipisah ke modul yang berbeda:

- `lexer.py` : **Lexical Analysis**
- `parser.py` : **Syntax & Semantic Analysis** (pembangun AST)
- `tac.py` : **Generate TAC**
- `main.py` : **Script eksekusi utama** (menjalankan pipeline dan mencetak output)

Berikut penjelasan fungsi masing-masing file secara spesifik.

### 3.1 `lexer.py` (Lexical Analysis)
**Kelas:** `Lexer`

Metode utama:
- `tokenize(self, text: str) -> List[Token]`

Logika:
1. Iterasi karakter dari `text`.
2. Mengabaikan whitespace.
3. Mengenali:
   - keyword: `while` (serta `if`/`goto` hanya dikenali),
   - ident: `[a-zA-Z_][a-zA-Z0-9_]*`,
   - integer: bilangan bulat,
   - operator: `+ - * /`,
   - relasional: `< > <= >= == !=`,
   - logika: `&& ||`,
   - tanda baca: `(` `)` `{` `}` `;` `=`.
4. Menambahkan token khusus `EOF`.

Output disimpan sebagai list token berbentuk:
- `{"type": <TOKEN_TYPE>, "value": <TOKEN_VALUE>}`

### 3.2 `parser.py` (Syntax & Semantic Analysis)
**Kelas:** `Parser`

Constructor:
- `Parser(tokens: Sequence[Token])`

Metode utama:
- `parse(self) -> AST`

Logika:
1. Memvalidasi struktur `while` sesuai grammar:
   - `while` `(` `<condition>` `)` `{` `<stmt_list>` `}`
2. Memvalidasi statement di dalam `{}` (assignment saja):
   - `IDENT '=' expr ';'`
3. Membangun AST (dictionary) dengan node:
   - `While`, `Assign`, `RelOp`, `BoolOp`, `BinOp`, `Var`, `Num`.

Parser menerima token dari `lexer.py` dan mengembalikan AST yang akan digunakan pada tahap TAC.

### 3.3 `tac.py` (Generate TAC)
**Kelas:** `TACGenerator`

Metode utama:
- `generate(self, ast: AST) -> str`

Logika:
1. Menggunakan label untuk membentuk struktur kontrol `while`:
   - `begin_label:` cek kondisi
   - `body_label:` eksekusi body saat kondisi benar
   - `end_label:` keluar loop saat kondisi salah
2. Menghasilkan instruksi branch:
   - untuk kondisi relasional `RelOp`:
     - `if <left> <op> <right> goto <true_label>`
     - `goto <false_label>`
   - untuk kondisi gabungan `BoolOp` (`&&` dan `||`) memakai label perantara.
3. Untuk ekspresi aritmetika (`BinOp`) dibuat temp baru:
   - `tN = <left> op <right>`

Output TAC berupa string multiline.

### 3.4 `main.py` (Eksekusi Pipeline)
**Fungsi:** menjalankan pipeline secara berurutan dan mencetak hasil.

Di dalam `main()`:
1. Membuat contoh source `while`.
2. Menjalankan **lexical**:
   - `Lexer().tokenize(source)`
3. Menjalankan **syntax/semantic**:
   - `Parser(tokens).parse()`
4. Menjalankan **TAC generation**:
   - `TACGenerator().generate(ast)`
5. Mencetak secara berurutan:
   - tokens,
   - AST,
   - TAC.

## 4. Kesimpulan
Program memenuhi simulasi tahapan kompilasi untuk konstruksi `while`:
- **`lexer.py`**: tokenisasi input string.
- **`parser.py`**: validasi sintaks/semantik dasar sekaligus pembentukan AST.
- **`tac.py`**: generasi three-address code berbasis **label** dan **goto**.
- **`main.py`**: orkestrasi pipeline dan demonstrasi contoh program `while`.

