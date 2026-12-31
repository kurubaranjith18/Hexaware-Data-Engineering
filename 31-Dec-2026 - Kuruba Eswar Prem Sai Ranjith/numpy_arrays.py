import numpy as np
num=[1,2,3,4,5,6]
print(num * 2   )
arr=np.array([10,20,30,40,50])
print(arr)
print(type(arr))

print(arr *2)

print(arr.ndim)
prr=np.array([[1,2,3],[4,5,6],[7,8,9],[1,2,3]])

print(prr.ndim)
print(prr.size)
print(prr.shape)
print(prr.itemsize)
print(prr.nbytes)

print(prr[0][2])

print(prr * 5)
mul=prr*5
print(prr.sum())
print(mul.sum())

arr = np.array([10, 20, 30, 40, 50])

marks = np.array([35, 60, 75, 25, 90])
print(marks >= 40)

marks = np.array([35, 60, 75, 25, 90])
print(marks[marks >= 40]) #Boolean Indexing

marks = np.array([35, 60, 75, 25, 90])
print(marks[(marks >= 40) & (marks <= 80)])

#Conditional Operators
marks = np.array([35, 60, 75, 25, 90])
result = np.where(marks >= 40, "Pass", "Fail")

print(result)

salary=np.array([30000,50000,40000,20000])
update=np.where(salary<50000,salary*2,salary*1)
print(update)

print(np.sqrt(arr))
print(np.square(arr))

a = np.array([10, 20, 30, 40], dtype=np.int8)
b = np.array([10, 20, 30, 40], dtype=np.int16)
c = np.array([10, 20, 30, 40], dtype=np.int32)
d = np.array([10, 20, 30, 40], dtype=np.int64)

print(a.nbytes)
print(b.nbytes)
print(c.nbytes)
print(d.nbytes)

arr = np.array([100, 200, 300], dtype=np.int64)

result = arr.astype(np.int8) # -128 to 127

print(result)
print(np.iinfo(np.int8).min)
print(np.iinfo(np.int8).max)

a = np.array([10, 20, 30])

b = a.copy()

b[0] = 999

print(a)
print(b)

a = np.array([10, 20, 30])

b = a.view()

b[0] = 999

print(a)
print(b)

a = np.array([10, 20, 30])

b = a.copy()
c = a.view()

print(np.shares_memory(a, b))
print(np.shares_memory(a, c))

a = np.array([10, 20, 30, 40, 50])

b = a[1:4] # slice is creating a view

b[0] = 999

print(a)
print(b)

a = np.array([10, 20, 30])

np.multiply(a, 2, out=a)

print(a)

class Product:
    def __init__(self, name:str, price:float):
        self.name =name
        self.price= price
p=Product("Laptop","Hello")
print(p.price)