import heapq
from collections import Counter

HEADER_BITS = 32


def tokenize(text, vocabulary):
    words = sorted((token for token in vocabulary if len(token) > 1), key=len, reverse=True)
    tokens = []
    i = 0
    while i < len(text):
        for word in words:
            if text.startswith(word, i):
                tokens.append(word)
                i += len(word)
                break
        else:
            if text[i] not in vocabulary:
                raise ValueError(f"{text[i]!r} tidak ada di character_set")
            tokens.append(text[i])
            i += 1
    return tokens


def build_tree(tokens):
    heap = [(count, i, ("leaf", token)) for i, (token, count) in enumerate(Counter(tokens).items())]
    heapq.heapify(heap)
    order = len(heap)
    while len(heap) > 1:
        count_a, _, left = heapq.heappop(heap)
        count_b, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (count_a + count_b, order, ("node", left, right)))
        order += 1
    return heap[0][2]


def build_codes(tree):
    codes = {}

    def walk(node, prefix):
        if node[0] == "leaf":
            codes[node[1]] = prefix or "0"
            return
        walk(node[1], prefix + "0")
        walk(node[2], prefix + "1")

    walk(tree, "")
    return codes


def serialize_tree(node, vocabulary):
    if node[0] == "leaf":
        return "1" + format(vocabulary.index(node[1]), "07b")
    return "0" + serialize_tree(node[1], vocabulary) + serialize_tree(node[2], vocabulary)


def deserialize_tree(bits, pos, vocabulary):
    stack = []
    while True:
        if pos >= len(bits):
            raise ValueError("data huffman terpotong")
        if bits[pos] == "0":
            pos += 1
            stack.append([])
            continue
        if pos + 8 > len(bits):
            raise ValueError("data huffman terpotong")
        node = ("leaf", vocabulary[int(bits[pos + 1:pos + 8], 2)])
        pos += 8
        while True:
            if not stack:
                return node, pos
            stack[-1].append(node)
            if len(stack[-1]) < 2:
                break
            node = ("node", stack[-1][0], stack[-1][1])
            stack.pop()


def encode(text, vocabulary):
    tokens = tokenize(text, vocabulary)
    if not tokens:
        return ""
    tree = build_tree(tokens)
    codes = build_codes(tree)
    bits = format(len(tokens), "032b")
    bits += serialize_tree(tree, vocabulary)
    bits += "".join(codes[token] for token in tokens)
    return bits


def decode(bits, vocabulary):
    if len(bits) < HEADER_BITS:
        raise ValueError("data huffman tidak ditemukan")
    total = int(bits[:HEADER_BITS], 2)
    tree, pos = deserialize_tree(bits, HEADER_BITS, vocabulary)
    tokens = []
    for _ in range(total):
        if pos >= len(bits):
            raise ValueError("data huffman terpotong")
        node = tree
        if node[0] == "leaf":
            pos += 1
        else:
            while node[0] != "leaf":
                if pos >= len(bits):
                    raise ValueError("data huffman terpotong")
                node = node[1] if bits[pos] == "0" else node[2]
                pos += 1
        tokens.append(node[1])
    return "".join(tokens)
