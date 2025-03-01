

import os

def ReadJson_1(ins):
    with open('Config/Exa_1.json','r') as f:
        json_example = f.read()
        print(json_example)
    return json_example

def WriteJson_1(ins):
    with open('Config/Exa_1_test.json','w') as f:
        f.write(ins)
    return ins