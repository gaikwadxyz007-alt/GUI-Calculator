import tkinter as tk

# window create
root = tk.Tk()
root.title("GUI Calculator")
root.geometry("300x400")

# input field
entry = tk.Entry(root, width=20, font=("Arial", 18), borderwidth=5)
entry.grid(row=0, column=0, columnspan=4, padx=10, pady=10)

# function
def click(num):
    current = entry.get()
    entry.delete(0, tk.END)
    entry.insert(0, str(current) + str(num))

def clear():
    entry.delete(0, tk.END)

def equal():
    try:
        result = eval(entry.get())
        entry.delete(0, tk.END)
        entry.insert(0, result)
    except:
        entry.delete(0, tk.END)
        entry.insert(0, "Error")

# buttons
buttons = [
    ('7',1,0),('8',1,1),('9',1,2),('/',1,3),
    ('4',2,0),('5',2,1),('6',2,2),('*',2,3),
    ('1',3,0),('2',3,1),('3',3,2),('-',3,3),
    ('0',4,0),('.',4,1),('=',4,2),('+',4,3)
]

for (text,row,col) in buttons:
    if text == "=":
        tk.Button(root,text=text,width=5,height=2,command=equal).grid(row=row,column=col)
    else:
        tk.Button(root,text=text,width=5,height=2,
                  command=lambda t=text: click(t)).grid(row=row,column=col)

tk.Button(root,text="C",width=20,height=2,command=clear).grid(row=5,column=0,columnspan=4)

root.mainloop()