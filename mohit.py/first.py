
fruits = ["mango", "orange", "grapes", "cherry"]
for i in fruits:
    print(i)
    fruits =["mango", "orange", "grapes", "cherry"]
    i=0
    while i < len(fruits):
        print(fruits[i])
        i=i+1
        a=(1,2,3,4)
        b= (5,6,7,8)
        c= (a + b)
        print(c)
        a=(1,2,3,4)*2
        print(a)
        a=(10,20,30,40)
        print(10 in a)
        a=(10,20,30,40,50,60,70)
        print(30,60)
colours = ["red", "green", "blue", "yellow", "red", "orange"]
print(colours.count("red"))
colours = ["red", "green", "blue", "yellow", "red", "orange"]
print(colours.index("blue"))
t = (10, 20, 30, 40, 50)
l = list(t)
print(l)
l = [10, 20, 30, 40, 50]
t = tuple(l)
print(t)