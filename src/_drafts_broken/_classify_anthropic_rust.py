import re, sys

E = '/root/apirank/src/_drafts_broken/enbody_anthropic_rust_2026.html'
Z = '/root/apirank/src/_drafts_broken/zhbody_anthropic_rust_2026.html'

H1 = 'class="text-3xl font-bold text-gray-900 mt-8 mb-4"'
H2 = 'class="text-2xl font-bold text-gray-900 mt-8 mb-4"'
H3 = 'class="font-semibold text-gray-900 mt-6 mb-2"'
P  = 'class="text-gray-700 leading-relaxed my-4"'
TD = 'class="px-4 py-3"'
TH = 'class="px-4 py-3 text-left"'
PRE = 'class="bg-gray-900 text-gray-100 rounded-lg p-4 overflow-x-auto my-4"'
CODE = 'class="bg-gray-100 text-gray-800 px-1.5 py-0.5 rounded text-sm"'

def conv(s):
    n = 0
    def sub1(pat, rep):
        nonlocal n
        s2, k = re.subn(pat, rep, s)
        n += k
        return s2
    # h1 / h2 / h3
    s = sub1(r'<h1>', f'<h1 {H1}>')
    s = sub1(r'</h1>', '</h1>')
    s = sub1(r'<h2>', f'<h2 {H2}>')
    s = sub1(r'</h2>', '</h2>')
    s = sub1(r'<h3>', f'<h3 {H3}>')
    s = sub1(r'</h3>', '</h3>')
    # paragraphs (only those without a class attr already)
    s = sub1(r'<p>', f'<p {P}>')
    s = sub1(r'</p>', '</p>')
    # table
    s = sub1(r'<table>', '<table class="table-token my-4">')
    s = sub1(r'<thead>', '<thead>')
    s = sub1(r'<tr>', '<tr>')
    s = sub1(r'<th>', f'<th {TH}>')
    s = sub1(r'</th>', '</th>')
    s = sub1(r'<td>', f'<td {TD}>')
    s = sub1(r'</td>', '</td>')
    # pre (keep is:raw on code)
    s = sub1(r'<pre><code is:raw>', f'<pre {PRE}><code is:raw>')
    # inline code -> styled span? keep <code> but give it a class
    s = sub1(r'<code>(?! is:raw)([^<]*)</code>', r'<code class="bg-gray-100 text-gray-800 px-1.5 py-0.5 rounded text-sm">\1</code>')
    # strong/em already fine
    return s, n

for path in (E, Z):
    s = open(path, encoding='utf-8').read()
    before = len(s)
    s2, n = conv(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'subs:', n, 'len', before, '->', len(s2))
    # sanity
    print('   h1:', len(re.findall(r'<h1 ', s2)), 'h2:', len(re.findall(r'<h2 ', s2)),
          'h3:', len(re.findall(r'<h3 ', s2)), 'p:', len(re.findall(r'<p ', s2)),
          'table:', len(re.findall(r'<table ', s2)), 'pre:', len(re.findall(r'<pre ', s2)))
    print('   raw code:', len(re.findall(r'<code is:raw>', s2)),
          'inline code:', len(re.findall(r'<code class=', s2)),
          'bare<pre>:', s2.count('<pre><code'))
