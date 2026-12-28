import re

import reports
from resources import out, res


def save(n, s):
    t = out / n
    u = t.with_suffix(".tmp")
    with u.open("x", encoding="utf-8") as f:
        f.write(s)
    u.replace(t)


def read(n):
    return (res / n).read_text()


color = """
vec3 officeInk(vec3 src){
  float lum=dot(src,vec3(.24,.65,.11));
  if(max(src.r,max(src.g,src.b))<0.11)return vec3(.985,.993,.989);
  if(src.r>src.g*1.24 && src.r>src.b*1.27) {
    if(src.g>0.48) return vec3(.62,.335,.04);
    return vec3(.73,.135,.18);
  }
  if(src.g>src.r*1.16 && src.g>src.b*1.06)return vec3(.028,.415,.235);
  if(src.b>src.r*1.34 && src.b>src.g*1.08)return vec3(.12,.34,.56);
  if(src.r>.54 && src.g>.5 && src.b<src.r*.78)return vec3(.06,.445,.27);
  if(lum<.6)return vec3(.32,.39,.39);
  return vec3(.095,.154,.163);
}
"""
flat = """
vec4 paper(vec4 src) {
 vec3 c=src.rgb;
 float lum=dot(c,vec3(.30,.56,.14));
 if(lum<.013 && src.a<.99)return vec4(.27,.36,.31,src.a*.18);
 if(lum<.075) return vec4(.995,1.,.998,src.a);
 if(lum<.18) return vec4(.936,.957,.95,src.a);
 if(lum<.27) return vec4(.855,.895,.876,src.a);
 if(c.b>c.r*1.24 && c.b>c.g*1.07)return vec4(.65,.72,.70,src.a);
 if(c.r>c.g*1.25 && c.r>c.b*1.25) {
   if(c.g>.38)return vec4(.16,.57,.39,src.a);
   return vec4(.84,.29,.28,src.a);
 }
 if(c.g>c.r*1.18 && c.g>c.b*1.07)return vec4(.10,.59,.34,src.a);
 if(c.r>.55 && c.g>.5 && c.b<c.r*.84)return vec4(.06,.50,.31,src.a);
 if(lum>.80)return vec4(.13,.21,.20,src.a);
 return vec4(.61,.70,.67,src.a);
}
"""
bg = (
    """
varying highp vec2 sheetClip;
vec4 sheet(vec4 texel) {
 vec2 pixelSize=vec2(dFdx(sheetClip.x),dFdy(sheetClip.y));
 vec2 view=floor(vec2(2.0)/max(abs(pixelSize),vec2(0.0001))+.5);
 vec2 p=gl_FragCoord.xy;
 p.y=view.y-p.y;
 vec4 tag=texture2D(tex0, vec2(0.00072,0.0014));
 if(tag.r>.975 && tag.g<.022 && tag.b>.66 && tag.b<.685 && tag.a>.95){
  float mode=floor(tag.b*255.+.5)-171.;
  vec2 v=p;
  if(mode<.5){
    if(view.y<756. && p.y>=99. && p.y<view.y-30. && p.x>411.)v.y+=66.;
    if(p.y>=99.0 && p.y<view.y-30.0 && p.x>411. && view.x>1400. && p.x<view.x-36.)
      v.x-=floor((view.x-1280.)/144.)*72.;
  } else if(mode>1.5 && view.y<780.) {
    if(p.y>=29.0)v.y+=50.;
  } else if(mode<1.5) {
    if(p.y<51.)v.y=31.;
  }
  if(p.y>view.y-30.)v.y=1024.-(view.y-p.y);
  else if(v.y>=990.)v.y=528.+mod(v.y-528.,440.);
  if(v.y<79. || p.y>=view.y-30.){
    if(p.y<29. && mode!=1. && p.x>view.x*.5-210. && p.x<view.x*.5+210.) v.x=floor(1024.+p.x-view.x*.5)+.5;
    else if(p.y<29. && p.x>251. && p.x<=view.x-240.)v.x=296.;
    else if(p.x>view.x-240.)v.x=2048.-(view.x-p.x);
    else if(p.x>1780.)v.x=1600.;
  }
  if(v.x>=2047.)v.x=1040.+mod(v.x-1040.,936.);
"""
    + reports.shader()
    + """
  if(v.x<5. && v.y<5.)v.x=6.;
  if(mode<.5 && p.y>view.y-30.)return vec4(.919,.942,.933,varyingColor.a);
  if(mode==1. && p.y<51.)return vec4(.907,.948,.927,varyingColor.a);
  return vec4(texture2D(tex0,v/vec2(2048.,1024.)).rgb,varyingColor.a);
 }
 vec4 c=varyingColor;
 if(texel.r>.99 && texel.g<.012 && abs(texel.b-.46667)<.003) {
   if(max(c.r,max(c.g,c.b))<.16) return vec4(.60,.69,.66,c.a*texel.a);
   texel.rgb=vec3(1.);
 }
 if(texel.r>.99 && texel.g<.012 && abs(texel.b-.6)<.003){
   // Use light conditional formatting for occupied cells. Leave terrain legible.
   if(c.b>.51 && c.b>c.r*1.2)return vec4(.97,.58,.54,c.a*texel.a*.65);
   texel.rgb=vec3(1.);
 }
 if(min(texel.r,min(texel.g,texel.b))>.993 && min(c.r,min(c.g,c.b))>.97)return vec4(.095,.165,.162,c.a*texel.a);
 if(c.r>.985 && c.g>.985 && c.b>.985) return texel*c;
 if(min(texel.r,min(texel.g,texel.b))>.97){
   if(c.r>.80 && c.g>.72 && c.b<.72)return vec4(.06,.54,.32,c.a*texel.a);
   if(c.r>.7 && c.g<.47 && c.b<.46)return vec4(.85,.21,.22,c.a*texel.a);
   if(c.g>.56 && c.g>c.r*1.2)return vec4(.07,.61,.36,c.a*texel.a);
   if(c.b>.51 && c.b>c.r*1.2)return vec4(.06,.44,.75,c.a*texel.a);
   if(max(c.r,max(c.g,c.b))<.115)return vec4(.96,.982,.972,c.a*texel.a);
 }
 return texel*c;
}
"""
)


def shaders():
    for t in ("texture", "vcolor_texture"):
        n = "shadersOGL/" + t
        save(
            n + ".vs",
            "varying vec2 sheetClip;\n"
            + read(n + ".vs").replace(
                "gl_Position = pos;", "gl_Position = pos; sheetClip=pos.xy;"
            ),
        )
        save(
            n + ".ps",
            read(n + ".ps")
            .replace("void main()", bg + "\nvoid main()")
            .replace("color *= varyingColor;", "color=sheet(color);"),
        )
    save(
        "shadersOGL/texture_alpha.ps",
        read("shadersOGL/texture_alpha.ps")
        .replace("void main()", color + "\nvoid main()")
        .replace(
            "color *= varyingColor;",
            "color *= vec4(officeInk(varyingColor.rgb),varyingColor.a);",
        ),
    )
    save(
        "shadersOGL/vcolor.ps",
        read("shadersOGL/vcolor.ps")
        .replace("void main()", flat + "\nvoid main()")
        .replace("gl_FragColor = varyingColor;", "gl_FragColor = paper(varyingColor);"),
    )


def layout():
    s = read("scripts/images.lua")
    s = s.replace(
        'Boxes["ui_box"] = UI_Box',
        """-- Space for the workbook ribbon and worksheet tabs.
 UI_Box.y = math.max(UI_Box.y, ScreenSizeY() >= 780 and 94 or 50)
 UI_Box.h = math.min(UI_Box.h, ScreenSizeY()-24)
 Boxes["ui_box"] = Rect2D(0,0,ScreenSizeX(),ScreenSizeY())""",
    )
    s = s.replace(
        'Location["building_1_0"] = Point(-25,-7)',
        """Location["building_1_0"] = Point(-15,-5)
 Location["building_2_1"] = Point(-8,-5)
 Location["building_2_0"] = Point(-22,-5)""",
    )
    # Keep the turn indicator on the unit's own tile.
    s = s.replace(
        'Location["combat/turn_icon_1.png"] = Point(-13,-14)',
        'Location["combat/turn_icon_1.png"] = Point(-12,26)',
    )

    # Move the two trajectory cues off the centre of each neighbouring cell.
    def adjust_arc(m):
        up = m[2] == "up"
        d = int(m[3])
        dx = -1 if d in (2, 3) else 1
        dy = -1 if d in (0, 3) else 1
        return (
            m[1]
            + "Point("
            + str((15 * dx - 9) if up else (-15 * dx - 10))
            + ","
            + str(9 + dy * (11 if up else -11))
            + ")"
        )

    s = re.sub(
        r'(Location\["combat/artillery_icon_(up|down)_([0-3])"\] = )Point\([^)]*\)',
        adjust_arc,
        s,
    )
    save("scripts/images.lua", s)
    s = read("scripts/islands.lua")
    for k, colors in {
        "green": ["205,233,217", "117,181,147", "151,213,181"],
        "red": ["255,230,218", "220,152,120", "255,198,169"],
        "dark": ["223,230,232", "154,173,178", "190,201,202"],
        "lost": ["221,228,238", "160,175,189", "199,207,220"],
    }.items():
        for j, suffix in enumerate(["", "_OL", "_highlight"]):
            key = 'Colors["region_' + k + suffix + '"] = GL_Color('
            s = re.sub(re.escape(key) + r"[0-9, ]+\)", key + colors[j] + ")", s)
    save("scripts/islands.lua", s)


names = """Profile_Button_Text|User   $1|用户 $1
Top_PowerGrid_1|POWER|电力
Top_PowerGrid_2|QUOTA|配额
Top_GridDefense_1|GRID|网络
Top_GridDefense_2|COVER|防护
Space_Info_Vek_Spawning|INCOMING|新增
Bonus_Block|Block 3 new entries  ($1/3)|阻挡新增单位 3 次 ($1/3)
Bonus_Block_Large|Block 3 new entries  ($1/3)|阻挡新增单位 3 次 ($1/3)
Bonus_Simple_Vek|Block 3 new entries|阻挡新增单位 3 次
Bonus_Grid|Grid loss under 3  (now $1)|电网损失低于 3（当前 $1）
Bonus_Mechs|Unit damage under 4  (now $1)|单元损伤低于 4（当前 $1）
Bonus_Simple_Grid|Grid loss under 3|电网损失低于 3
Bonus_Simple_Mechs|Unit damage under 4|单元损伤低于 4
Pod_Objective|Secure the ZIP file|保护 ZIP 文件
Pod_Detected|File received|已收到文件
Pod_Failed|ZIP file lost|ZIP 文件已丢失
Tile_ground_Title|Standard cell|普通单元格
Tile_ground_Text|No restrictions.|无额外限制。
Tile_water_Title|Water zone|水域
Tile_forest_Title|Forest zone|林区
Tile_mountain_Title|Mountain|山地
Tile_powered_Title|Occupied site|居民楼
PunchMech|Field team|近战组
TankMech|Line team|直射组
ArtiMech|Range team|远程组
Enemy_Activity_1|UPDATE|更新
Enemy_Activity_2|PROCESSING|正在处理
Combat_Attack_Order|Queue|顺序
Combat_Attack_Order_Top|Task|任务
Combat_Attack_Order_Bottom|Order|顺序
Button_MainContinue|Open recent|打开最近文件
Button_MainNew|New workbook|新建工作簿
Button_MainCredits|About|关于
Button_MainOptions|Preferences|选项
Button_MainQuit|Close|关闭
Button_MainProfile|Account|账户
Button_MainStats|Reports|统计报表
Button_MainAchievs|Milestones|里程碑
Button_EndTurn|Submit|提交
Button_Undo|Undo|撤销移动
Button_UndoTurn|Reset row|重置本轮
Button_UndoTurnUsed|Reset used|已重置
Button_Escape_Menu|Home|首页
Button_Escape_Options|Preferences|选项
Button_Escape_Quit|Save and close|保存并关闭
Button_Escape_Continue|Resume|继续
Button_Escape_Ach|Milestones|里程碑
Objective_EnemyRetreat|Due in|剩余
Objective_EnemyRetreat2|cycles|轮
Objective_EnemyRetreat3|cycle|轮
Objective_Title|Action items|待办事项
Objective_Title_One|Action item|待办事项
Objective_Title_Final|Priority item|首要事项
State_Player|Edit allocation|编辑分配
State_Enemy|Processing|正在处理
State_Start|Review started|开始审核
State_Complete|Review complete|审核完成
State_Turns|$1 cycles remaining|剩余 $1 轮
State_LastTurn|Final cycle|最后一轮
State_Disabled|Offline|已停用
Button_Button_Objectives|Action items|待办事项
Top_Power|POWER|电力
Top_Grid|GRID|网络
Top_Defense|COVER|防护
Button_Deployment_Done|Confirm|确认分配
Deploying_Mech|Assign $1|分配 $1
Deploying_Instructions|Select a highlighted cell|选择突出显示的单元格
Deploying_Complete|Allocation ready|分配完成
Deploying_Confirm|You can adjust entries before confirming|确认前仍可调整位置
Deploy_Remaining|Pending items|待分配
Mission_Normal|Open issues|待处理
Mission_None|No open issues|无未决事项
Mission_Hard|High priority|高优先级
Mission_Map_Deploy|Open sheet|打开工作表
Alert_Warning|NOTICE|注意
Alert_Attacking|ON HOLD|已暂停攻击
Overlay_Title|Task order|任务顺序
TipTitle_Overlay|Task order|任务顺序
TipTitle_Order|Task order|任务顺序
Alert_Unused|POWER AVAILABLE|可用电力
Alert_Incoming|NEW FILE|收到文件
Alert_PodSecured|FILE SAVED|文件已保存
Alert_Threat|AT RISK|存在风险
Alert_Cleared|CANCELED|已取消
Pilot_TurnOver|Done|已完成
Skip_Units_Title|Submit changes|提交更改
Reset_Turn_Title|Reset current row|重置本轮
Button_Hangar_Start|Start plan|启动计划
Button_Hangar_Ach|Milestones|里程碑
Button_Hangar_Back|Back|返回
Button_Upgrade_Test|Test unit|测试单元
Victory_Title|Region complete|区域完成
Victory_Civilians|Population covered|覆盖人口
Button_Continue|Continue|继续"""


def words():
    for k, folder in enumerate(["", "chinese/"]):
        for file in ["Global", "New", "Objectives", "Tooltips", "Pawns"]:
            n = "scripts/localization/" + folder + file + ".csv"
            d = {l.split("|")[0]: l.split("|")[k + 1] for l in names.splitlines()}
            s = (res / n).read_bytes().decode("utf-8")
            r = re.sub(
                '(?m)^([A-Za-z0-9_]+),("[^"]*"|[^,\r\n]*)',
                lambda m: m[1] + "," + d[m[1]] if m[1] in d else m[0],
                s,
            )
            save(n, r)


if __name__ == "__main__":
    shaders()
    layout()
    words()
