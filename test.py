def b():
    print(var_global)

def a():
    var_global = 1
    b()
    return
