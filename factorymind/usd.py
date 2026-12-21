"""Export the current machine state as a standalone ASCII OpenUSD stage."""
COLORS={"NORMAL":(0.12,0.70,0.45),"WARNING":(1.0,0.66,0.10),"CRITICAL":(0.95,0.15,0.18),"PAUSED":(0.28,0.48,0.85)}
def cube(name,pos,scale,color,indent="    "):
    return f'''{indent}def Cube "{name}" {{
{indent}    double size = 1
{indent}    double3 xformOp:translate = {tuple(pos)}
{indent}    double3 xformOp:scale = {tuple(scale)}
{indent}    uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:scale"]
{indent}    color3f[] primvars:displayColor = [{tuple(color)}] (interpolation = "constant")
{indent}}}
'''
def export(state):
    out = '#usda 1.0\n(\n    defaultPrim = "Factory"\n    metersPerUnit = 1\n    upAxis = "Y"\n)\n\ndef Xform "Factory" {\n'
    out += cube("Floor",(0,-0.15,0),(17,.3,10),(.18,.24,.28))
    out += cube("Conveyor",(0,.4,1),(14,.6,1.3),(.32,.38,.42))
    for m in state["machines"]:
        name=m["id"].replace("-","_")
        x,_,z=m["pos"]; r=m["reading"]; col=COLORS[m["state"]]
        out += f'''    def Xform "{name}" {{
        custom string factory:machineId = "{m['id']}"
        custom string factory:status = "{m['state']}"
        custom float factory:temperature = {r['temperature']}
        custom float factory:vibration = {r['vibration']}
        custom int factory:rpm = {r['rpm']}
        double3 xformOp:translate = ({x}, 0, {z})
        uniform token[] xformOpOrder = ["xformOp:translate"]
'''
        out+=cube("Base",(0,.2,0),(3.4,.4,2.8),(.25,.31,.36),"        ")
        out+=cube("Housing",(0,1.4,0),(2.8,2.0,2.2),(.42,.49,.54),"        ")
        out+=cube("StatusBeacon",(0,2.75,0),(.45,.45,.45),col,"        ")
        out+="    }\n"
    return out+"}\n"
