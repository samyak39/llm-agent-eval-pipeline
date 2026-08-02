def add(a, b):
    return a + b

def divide(a, b):
    return a / b        # BUG: crashes on b == 0 instead of returning None
