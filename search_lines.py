def search_lines(lines,word):
    word = word.lower()
    result = []
    for i,line in enumerate(lines, start=0):
        if word in line.lower():
            result.append(i)
    return result