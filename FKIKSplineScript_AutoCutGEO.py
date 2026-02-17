import maya.cmds as cmds
import math

#generalist definitions

MyRig_Root_GRP_STR = "MyRig_Root_GRP"
DO_NOT_TOUCH_GRP_STR = "DO_NOT_TOUCH_GRP"
My_CTRL_GRP_STR = "My_CTRL_GRP"
Chest_CTRL_GRP_STR = "Chest_CTRL_GRP"
Lft_Arm_CTRL_GRP_STR = "Lft_Arm_CTRL_GRP"
Rgt_Arm_CTRL_GRP_STR = "Rgt_Arm_CTRL_GRP"
Lft_Leg_CTRL_GRP_STR = "Lft_Leg_CTRL_GRP"
Rgt_Leg_CTRL_GRP_STR = "Rgt_Leg_CTRL_GRP"

general_JNT_rad = 0.25
Bind_JNT_rad = 0.75

IK_JNT_Chain = []
FK_JNT_Chain = []
bind_JNT_List = []
IK_Spine_CTRL_GRP= []
offSet_IK_List = []
FK_Spine_CTRL_GRP = []
offSet_FK_List = []

IK_Q = 7
FK_Q =math.floor(IK_Q/2)+1

CTRL_Scale = 3

CutCubeDim = 30



def getDistance(dot1, dot2):
    vector = [dot1[0]-dot2[0], dot1[1]-dot2[1], dot1[2]-dot2[2]]
    return math.sqrt(vector[0]**2+vector[1]**2+vector[2]**2)
    
def orientMyChain(joint_Chain, JNT_Rot_Order, JNT_Orientation, Second_Axis_Ori):
    for i in range(len(joint_Chain)):
        cmds.setAttr(joint_Chain[i]+".displayLocalAxis", False)
        cmds.joint(joint_Chain[i], edit=True, roo=JNT_Rot_Order, oj=JNT_Orientation,sao=Second_Axis_Ori)
	#Thgis setup is the same as the
	#Primary axis X, Secondary Z,  secondary axis world orientation +x
	#oj is a String of the types {"xyz", "yzx", "zxy", "zyx", "yxz", "xzy", none}
	    #1st first letter accounts for the primary axis (from the JNT to its child)
	    #2nd letter accounts for the rest of axis and depend on the SAO (SecondaryAxisOrientation)
    #sao is a String of the types {"xup", "xdown", "yup", "ydown", "zup", "zdown", none}
        #First learn to understand the damn OrientJoint Tool to use this, for fuck's sake.
    return joint_Chain



#Rigging Functionalities

def cutGEO(*args):
    CutPieces_GRP = []
    mySelection = ["Man_Torso_GEO", "Spine1_IK_JNT"]
    if(len(mySelection) == 2):
        if(cmds.objectType(cmds.listRelatives(mySelection)[0])!="mesh" or cmds.objectType(mySelection[1])!="joint"):
            cmds.warning("Hey, you, bruv, select the Geometry you want to cut and the guiding joints")
        else:
            cmds.select(mySelection[1], hi = True)
            mySelection[1] = cmds.ls(selection=True)
            BoolCutHeight = cmds.xform(mySelection[1][1], query=True, translation=True)
            for i in range(len(mySelection[1])-1):
                cutHeight = cmds.xform(mySelection[1][i], query = True, ws=True, translation=True)
                newSel = cmds.duplicate(mySelection[0])
                if(i == 0):
                    myCutter = cmds.polyCube( n="cutCube", w=CutCubeDim, h=BoolCutHeight[0]*4, d=CutCubeDim)
                    cutHeight = cutHeight[1]-BoolCutHeight[0]*2
                elif(i < len(mySelection[1])-2):
                    myCutter = cmds.polyCube( n="cutCube", w=CutCubeDim, h=BoolCutHeight[0], d=CutCubeDim)
                    cutHeight = cutHeight[1]-BoolCutHeight[0]/2
                else:
                    myCutter = cmds.polyCube( n="cutCube", w=CutCubeDim, h=BoolCutHeight[0]*2, d=CutCubeDim)
                    cutHeight = cutHeight[1]
                cmds.setAttr(myCutter[0]+".translateY", cutHeight)
                newCutPiece = cmds.polyBoolOp(newSel, "cutCube", op=3, n="GEO_Spine_Piece"+str(i+1), ch=False)
                if(i > 0):
                    cmds.parent(newCutPiece, mySelection[1][i])
                else:
                    cmds.parent(newCutPiece, "waist_FK_JNT")
            cmds.DeleteHistory()
            cmds.setAttr(mySelection[0]+".visibility", False)            
    else:
        cmds.warning("Bruv, that is not allowed :D")


def create_JNTs(LOC_Sel):
    IK_JNT_Chain = []
    FK_JNT_Chain = []
    LOC_Hip_pos = cmds.xform(LOC_Sel[0], query=True, translation=True, worldSpace=True)
    LOC_Waist_pos = cmds.xform(LOC_Sel[1], query=True, translation=True, worldSpace=True)
    LOC_baseNeck_pos = cmds.xform(LOC_Sel[2], query=True, translation=True, worldSpace=True)
    LOC_dist = getDistance(LOC_Waist_pos, LOC_baseNeck_pos)
    cmds.delete(LOC_Sel)
    
    cmds.joint(p=LOC_Waist_pos, name="waist_IK_JNT", rad=Bind_JNT_rad)
    cmds.joint(p=LOC_Waist_pos, name="waist_FK_JNT", rad=Bind_JNT_rad)
    newLocation = [LOC_Waist_pos[0],LOC_Waist_pos[1]+LOC_dist/2,LOC_Waist_pos[2]]
    cmds.joint(p=LOC_Hip_pos, name="hip_FK_JNT", rad=Bind_JNT_rad)
    cmds.joint(p=LOC_baseNeck_pos, name="baseNeck_IK_JNT", rad=Bind_JNT_rad)
    cmds.joint(p=newLocation, name="chest_IK_JNT", rad=Bind_JNT_rad)
    cmds.parent("chest_IK_JNT", world=True)
    cmds.parent("baseNeck_IK_JNT",world=True)
    
    bind_JNT_List = ["waist_IK_JNT","chest_IK_JNT","baseNeck_IK_JNT"]
    
    for i in range(IK_Q):
        print(i)
        newLocation = [LOC_Waist_pos[0],LOC_Waist_pos[1]+i*LOC_dist/6,LOC_Waist_pos[2]]
        newJNT = cmds.joint(p=newLocation, name="Spine"+str(i+1)+"_IK_JNT", rad =general_JNT_rad)
        IK_JNT_Chain.append(newJNT)
    cmds.parent("Spine1_IK_JNT", world=True)
    for i in range(FK_Q):
        newLocation = [LOC_Waist_pos[0],LOC_Waist_pos[1]+i*LOC_dist/3,LOC_Waist_pos[2]]
        newJNT = cmds.joint(p=newLocation, name="Spine"+str(i+1)+"_FK_JNT", rad = general_JNT_rad)
        FK_JNT_Chain.append(newJNT)
    cmds.parent("Spine1_FK_JNT", world=True)
    

    orientMyChain(IK_JNT_Chain,"zxy","xzy","xup")
    orientMyChain(FK_JNT_Chain,"zxy","xzy","xup")
    
    return bind_JNT_List, IK_JNT_Chain, FK_JNT_Chain

def enableTwistControls(myHDL, Bind_JNTs):
    #To make the correct twist options:
    #Forward axis: PosX, UP Axis: PosY, UpVector: 0.0.1 and UpVector2:0.0.1
    cmds.setAttr(myHDL+".dTwistControlEnable", True)
    cmds.setAttr(myHDL+".dWorldUpType", 4)
    cmds.setAttr(myHDL+".dForwardAxis", 0)
    cmds.setAttr(myHDL+".dWorldUpAxis", 0)
    cmds.setAttr(myHDL+".dWorldUpVectorY", 0)
    cmds.setAttr(myHDL+".dWorldUpVectorZ", 1)
    cmds.setAttr(myHDL+".dWorldUpVectorEndY", 0)
    cmds.setAttr(myHDL+".dWorldUpVectorEndZ", 1)
    cmds.setAttr(myHDL+".dTwistValueType", 1)
    ##It is imposible to set an attribute that is suposed to be connected through the Node Editor or Hypergraf!
    #It is imperative to use connectAttr, obviously. I went there, stayed for almost two hours, just do it...
    cmds.connectAttr(Bind_JNTs[0]+".worldMatrix", myHDL+".dWorldUpMatrix")
    cmds.connectAttr(Bind_JNTs[2]+".worldMatrix", myHDL+".dWorldUpMatrixEnd")

def createIKSpline(joint_Chain, Bind_JNT):
    myHDL, myEFF, myCRV = cmds.ikHandle(sj=joint_Chain[0],
                                        ee=joint_Chain[len(joint_Chain)-1],
                                        solver="ikSplineSolver", ns=1)
    enableTwistControls(myHDL, Bind_JNT)
    
    cmds.setAttr(myHDL+".visibility", False)
    cmds.setAttr(myCRV+".visibility", False)
    cmds.setAttr(myCRV+".inheritsTransform", False)
    cmds.setAttr(myEFF+".visibility", False)
    
    cmds.select(myCRV)
    myCRV = cmds.rename("IK_Spine_Spline_CRV")
    cmds.select(myHDL)
    myHDL = cmds.rename("IK_Spine_Spline_HDL")
    cmds.select(myEFF)
    myEFF = cmds.rename("IK_Spine_Spline_EFF")

    return myHDL, myEFF, myCRV

def enableSquatchStretch(myCRV, myJNTs):
    myCurveInfo_Node = cmds.shadingNode("curveInfo", n = "Spine_CRV_Info", asUtility = True)
    myMultiplier_Node = cmds.shadingNode("multiplyDivide", n = "Spine_CRV_Length_Normalizer_DIV", asUtility = True)
    cmds.connectAttr(myCRV+".worldSpace[0]", myCurveInfo_Node+".inputCurve")
    myCRV_ArcLen = cmds.getAttr(myCurveInfo_Node+".arcLength")
    cmds.connectAttr(myCurveInfo_Node+".arcLength", myMultiplier_Node+".input1.input1X")
    cmds.setAttr(myMultiplier_Node+".input2.input2X", myCRV_ArcLen)
    cmds.setAttr(myMultiplier_Node+".operation", 2)
#OPERATION -->>  0: NO OPERATION, 1: MULTIPLICATION, 2: DIVISION, 3: POWER#
    for i in range(len(myJNTs)-1):
        cmds.connectAttr(myMultiplier_Node+".output.outputX", myJNTs[i]+".scale.scaleX")
    

def CTRL_Color(my_CTRL, my_Color):
    my_CTRL_Shape = cmds.listRelatives(my_CTRL, shapes=True)[0]
    cmds.setAttr(my_CTRL_Shape+".overrideEnabled", True)
    cmds.setAttr(my_CTRL_Shape+".overrideColor", my_Color)
    
def create_IK_CTRLs(bind_JNT_GRP, color_index):
    IK_Spine_CTRL_GRP = []
    IK_Spine_offSet_GRP = []
    for i in range(len(bind_JNT_GRP)):
        ctrlName = bind_JNT_GRP[i]
        ctrlName = ctrlName.replace("_JNT", "_CTRL")
        pos = cmds.xform(bind_JNT_GRP[i], query = True, translation = True)
        my_CTRL = cmds.circle(name=ctrlName, r=CTRL_Scale, nr=(0, 1, 0))
        CTRL_Color(my_CTRL, color_index)
        
        offset_GRP = cmds.group(em=True, n=ctrlName + "_offset_GRP")
        cmds.makeIdentity(apply=True)
        cmds.DeleteHistory()
        cmds.parent(my_CTRL[0], offset_GRP)
        cmds.xform(offset_GRP, translation=pos)
        cmds.parentConstraint(my_CTRL, bind_JNT_GRP[i])
        IK_Spine_CTRL_GRP.append(my_CTRL)
        IK_Spine_offSet_GRP.append(offset_GRP)
    return IK_Spine_CTRL_GRP, IK_Spine_offSet_GRP

def createAnyCTRL(myJoint1, myJoint2, myCTRL_Scale, relativeRot, relativePos, myColor):
    my_CTRL = cmds.circle(name=myJoint2+"_CTRL", r=myCTRL_Scale, c= relativePos)
    cmds.rotate(relativeRot[0],relativeRot[1],relativeRot[2], my_CTRL[0]) 
    CTRL_Color(my_CTRL, myColor)
    
    cmds.makeIdentity(apply = True)
    cmds.DeleteHistory()
    offSet_GRP = cmds.group(name=my_CTRL[0]+"_OffSet_GRP", empty=True)
    cmds.parent(my_CTRL[0], offSet_GRP)
    JNT_Pos = cmds.xform(myJoint1, query=True, translation = True, worldSpace=True)
    cmds.xform(offSet_GRP, translation=JNT_Pos)
    orient_CONS = cmds.orientConstraint(myJoint1, offSet_GRP)
    cmds.delete(orient_CONS)
    cmds.parentConstraint(my_CTRL[0],myJoint2)

    return my_CTRL, offSet_GRP    

def create_FK_CTRLs(FK_JNT_Chain, color_index):#normaly FK CTRL are blue, so index shall be 18
    CTRL_List = []
    offSet_List = []
    for i in range(len(FK_JNT_Chain)-1):
        
        my_CTRL, offSet_GRP = createAnyCTRL(FK_JNT_Chain[i], FK_JNT_Chain[i], CTRL_Scale/2,
                                            (0,90,0), (0,-4,1), color_index)
        CTRL_List.append(my_CTRL[0])
        offSet_List.append(offSet_GRP)
            
    for i in range(len(offSet_List)-1):
        cmds.parent(offSet_List[i+1], CTRL_List[i])
    
    my_CTRL, offSet_GRP = createAnyCTRL("waist_IK_JNT", "waist_FK_JNT", CTRL_Scale,
                                        (-90,0,0), (0,0,-2), color_index)
    CTRL_List.append(my_CTRL)
    offSet_List.append(offSet_GRP)
    return CTRL_List, offSet_List

def groupUpChest():
    cmds.group(n = MyRig_Root_GRP_STR, em=True, w=True)
    cmds.group(n = DO_NOT_TOUCH_GRP_STR, em=True, w=True)
    cmds.group(n = My_CTRL_GRP_STR, em=True, w=True)
    cmds.group(n = Chest_CTRL_GRP_STR, em=True, w=True)
    cmds.select(clear=True)
    cmds.select("waist_IK_JNT", add=True)
    cmds.select("chest_IK_JNT", add=True)
    cmds.select("baseNeck_IK_JNT", add=True)
    cmds.select("Spine1_IK_JNT", add=True)
    cmds.select("Spine1_FK_JNT", add=True)
    cmds.select("IK_Spine_Spline_HDL", add=True)
    cmds.select("IK_Spine_Spline_CRV", add=True)
    my_OBJs = cmds.ls(selection=True)
    cmds.parent(my_OBJs, "DO_NOT_TOUCH_GRP")
    cmds.select(clear=True)
    cmds.select("waist_IK_CTRL_offset_GRP", add=True)
    cmds.select("chest_IK_CTRL_offset_GRP", add=True)
    cmds.select("baseNeck_IK_CTRL_offset_GRP", add=True)
    cmds.select("Spine1_FK_JNT_CTRL_OffSet_GRP", add=True)
    cmds.select("waist_FK_JNT_CTRL_OffSet_GRP", add=True)
    my_OBJs = cmds.ls(selection=True)
    cmds.parent(my_OBJs, Chest_CTRL_GRP_STR)
    cmds.parent(DO_NOT_TOUCH_GRP_STR, MyRig_Root_GRP_STR)
    cmds.parent(Chest_CTRL_GRP_STR, My_CTRL_GRP_STR)
    cmds.parent(My_CTRL_GRP_STR, MyRig_Root_GRP_STR)

def rigg(*args):
    LOC_Sel = cmds.ls(selection=True)
    if(len(LOC_Sel)!=3):
        cmds.warning("Bruv, we need three Locators.")
    else:
        if(cmds.objectType(LOC_Sel[0])!="transform" or cmds.objectType(LOC_Sel[1])!="transform"
                                                    or cmds.objectType(LOC_Sel[2])!="transform"):
            cmds.warning("We need three locators, please... Ain't asking that much, am I?")
        else:
            cmds.warning("There you go, let's start, bruv")
            bind_JNT_List, IK_JNT_Chain, FK_JNT_Chain = create_JNTs(LOC_Sel)
            
            torso_HDL, torsoEFF, torsoCRV = createIKSpline(IK_JNT_Chain, bind_JNT_List)
            skin_cluster = cmds.skinCluster(torsoCRV, bind_JNT_List, mi=3, name=torsoCRV+"_skinCluster")[0]
            
            IK_Spine_CTRL_GRP, offSet_IK_List  = create_IK_CTRLs(bind_JNT_List,22) #22: Light Yellow
            FK_Spine_CTRL_GRP, offSet_FK_List  = create_FK_CTRLs(FK_JNT_Chain,18) #18: Light Blue
            
            cmds.parentConstraint(FK_Spine_CTRL_GRP[2], offSet_IK_List[2], mo = True)
            cmds.parentConstraint(FK_Spine_CTRL_GRP[1], offSet_IK_List[1], mo = True)
            cmds.parentConstraint(IK_Spine_CTRL_GRP[0], offSet_FK_List[3], mo = True)
            groupUpChest()
            enableSquatchStretch(torsoCRV, IK_JNT_Chain)
            cutGEO()

    
#Interface <3

window_name="Rigg_tool"
window_title="IK_FK_Spine_Rig!"
window_W=250
window_H=50

def create_window():
    if cmds.window(window_name, query=True, exists=True):
        cmds.deleteUI(window_name)
    cmds.window(window_name)
    cmds.window(window_name, edit=True, w=window_W+3, h=window_H+5, title=window_title,
                mnb=False, mxb=False,s=False, rtf=True)
    
    cmds.columnLayout("main_col", w=window_W, h=window_H)
    cmds.rowLayout("row_lay",w=window_W, nc=3)
    create_customUI()
    cmds.showWindow(window_name)

#LAYOUT
def create_customUI():
    cmds.columnLayout("General_Layout", w=window_W, h=window_H)
    cmds.rowLayout("TopButtons", nc=2, w=window_W, h = window_H)
    cmds.button("cutGEO_Button", label="Cut!", w=window_W/2, h=window_H, command=cutGEO)
    cmds.button("rigg_Button", label="Create!", w=window_W/2, h=window_H, command=rigg)
    

create_window()