import marshal, dis

co = marshal.load(open("chall.marshal", "rb"))

print("co_name:", co.co_name)
print("co_filename:", co.co_filename)
print("consts:", len(co.co_consts))

for c in co.co_consts:
    if isinstance(c, str) and len(c) > 200:
        print("\n[FOUND BIG STRING]")
        print(c[:200], "...")
