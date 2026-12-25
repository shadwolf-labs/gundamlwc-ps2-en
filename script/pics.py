"""English for the pictures: picture name -> {field name: text}. Text: str, or list = one entry per line found in the field
(None keeps that line). Options in a tuple: (text, dict(align="l/c/r", x0=keep everything left of this column, size=px))."""
def seq(p, names): return dict(zip(p, names))
P = {}
yes, no = "Yes", "No"
P["mc_bunsho01"] = {
 "mc_msg01": ["Formatting the", "MEMORY CARD (PS2)..."], "mc_msg02": "Load data?", "mc_msg03": "The save data is corrupted.",
 "mc_msg04": "There is no save data.", "mc_msg05": "Could not load the data.", "mc_msg06": "Loading save data...",
 "mc_msg07": "Save data loaded.", "mc_msg08": "Save data?", "mc_msg09": ["The MEMORY CARD (PS2) is not", "formatted. Format it now?"],
 "mc_msg10": "Could not save the data.", "mc_msg11": "Overwrite the existing data?", "mc_msg12": "Saving data...",
 "mc_msg13": "Data saved.", "mc_msg14": ["There is no MEMORY CARD (PS2)", "in MEMORY CARD slot 1."],
 "mc_msg15": ["Not enough free space on the", "MEMORY CARD (PS2)."], "mc_msg16": ["Checking the", "MEMORY CARD (PS2)..."],
 "mc_msg17": "Autoload complete.", "mc_msg18": ["Do not turn off or reset the console,", "or remove or insert the", "MEMORY CARD (PS2)!"],
 "mc_msg19": "Format failed.", "mc_hai": yes, "mc_iie": no}
P["mc_bunsho02"] = {
 "mc_msg20": ["If you start now, you cannot save.", "Is that all right?"], "mc_msg21": ["To save data for this game you need", ("", dict(gap=(0, "", 31, "KB or more.")))],
 "mc_msg22": ["Insert a MEMORY CARD (PS2) into", "MEMORY CARD slot 1."],
 "mc_msg23": ["To continue the game, press", ("", dict(x0=41))], "mc_msg24": ["To return to the game, press", ("", dict(x0=41))],
 "mc_msg25": ["To start the game, press", ("", dict(x0=41))], "mc_msg26": "Autosave complete.",
 "mc_msg27": ["Not enough free space on the MEMORY", "CARD (PS2). To save data for this game,", ("", dict(gap=(0, "need", 57, "KB or more is needed.")))],
 "mc_msg28": ["The options have been changed.", "Save them?"],
 "mc_inport_msg_01": ["Searching the MEMORY CARD (PS2) for", "\"Mobile Suit Gundam\" data..."],
 "mc_inport_msg_02": "Import complete.", "mc_inport_msg_03": ["There is no data to import on the", "MEMORY CARD (PS2) in", "MEMORY CARD slot 1."],
 "mc_inport_msg_04": "Importing data..."}
P["mc_bunsho03"] = {"mc_msg29": [("", dict(gap=(0, "Now", 60, "more mobile suits can be used."))), "(versus and extra only)"],
 "mc_msg30": ["No new mobile suits", "became available."]}
L = "l"
def rows(pre, *t): return {"%s_%d" % (pre, i + 1): (x, dict(align="l", bullet=x.startswith("*"))) for i, x in enumerate(t)}
E1 = {}
for k, t in {
 "map01_e1": ("*Diversion ahead of Operation Odessa", "*Assault on enemy patrol units", ""),
 "map02_e1": ("*Rear support for Operation Odessa", "*Escort of a Big Tray-class land battleship", ""),
 "map04_e1": ("*Assault on enemy mobile units on the move", "*Shoot down Gaw carriers with vital supplies", ""),
 "map03_e1": ("*Stop enemy units from joining up", "*Ambush in the ruined city", "*Sweep of enemy mobile suits"),
 "map01_e2": ("*Engage and destroy the unidentified", " weapon sighted near California Base", ""),
 "map05_e1": ("*Search for stranded friendly mobile suits", "*Escort them out of the combat zone", ""),
 "map08_e1": ("*Intercept enemy units dropping on Jaburo", "*Defend the underground entrances", ""),
 "map09_e1": ("*Wipe out the enemy mobile suits that", " have broken into Jaburo", "*Defend armored hatch E-22"),
 "map11_e1": ("*Assault on a supply dump", "*Find and destroy the stockpiled supplies", "*Destroy the Gallop"),
 "map10_e1": ("*Operation to retake California Base", "*Stop the Zanzibar from launching", ""),
 "map10_e2": ("*Operation to retake California Base", "*Sweep mobile suits around the catapult")}.items(): E1.update(rows("tb_" + k, *t))
P["tb_misn_gai_e1"] = E1
E2 = {}
for k, t in {
 "map04_e2": ("*Enter the enemy-held zone", "*Capture or destroy the new enemy weapon", "*Wipe out the enemy mobile suit unit"),
 "map06_e1": ("*Defense of the North Pole Base", "*Protect the new mobile suit \"Alex\"", ""),
 "map07_e1": ("*Defend the nuclear storage base built in", " secret where the colony fell in Australia", ""),
 "map12_v1": ("*Mock battle between Federation", " mobile suit platoons", "*Uses the ground-type Gundam"),
 "map13_v1": ("*Protect the downed Midea transport until", " it is repaired and leaves the front line", "")}.items(): E2.update(rows("tb_" + k, *t))
P["tb_misn_gai_e2"] = E2
Z1 = {}
for k, t in {
 "map01_z1": ("*Attack Midea transports carrying vital", " supplies", ""),
 "map05_z1": ("*Find and destroy the mobile suit of a spy", " fleeing with our classified documents", ""),
 "map02_z1": ("*Assault on an enemy supply base", "*Destroy a Big Tray-class land battleship", ""),
 "map04_z1": ("*Escort Gaw carriers with vital supplies", "", ""),
 "map03_z1": ("*Support friendly units withdrawing from", " the European front", "*Hold off the pursuing enemy for a set time"),
 "map08_z1": ("*Take part in the drop on Jaburo", "*Find and destroy an underground entrance", ""),
 "map08_z2": ("*Secure drop points for the Jaburo", " landing", "*Destroy gun turrets and pillboxes"),
 "map09_z1": ("*Sabotage inside Jaburo", "*Destroy armored hatch E-22", ""),
 "map11_z1": ("*Defend the supply dump", "*Protect the supplies and the Gallop", ""),
 "map10_z1": ("*Defense of California Base", "*Support the Zanzibar's launch", ""),
 "map10_z2": ("*Last stand at California Base", "")}.items(): Z1.update(rows("tb_" + k, *t))
P["tb_misn_gai_z1"] = Z1
Z2 = {}
for k, t in {
 "map04_z2": ("*Retake the Apsaras captured by the enemy", "*Guard it until the recovery team arrives", ""),
 "map06_z1": ("*Assault on the Federation North Pole Base", "*Find and destroy the new enemy mobile suit", ""),
 "map07_z1": ("*Assault on Torrington Base", "*Wipe out the defenders and take the base", "")}.items(): Z2.update(rows("tb_" + k, *t))
Z2.update(rows("tb_map14_v1", "*Destroy the Big Tray-class land battleship", " at the heart of the enemy force that has"))
Z2["tb_map14_z1_3"] = (" our friendly units surrounded", dict(align="l", bullet=False))
P["tb_misn_gai_z2"] = Z2
MAPS = ["Norman Wells, Canada", "European Mountains", "Ruined City, Asia", "Zeon Firing Range", "Himalaya Mountains", "North Pole Base", "Torrington Base",
        "Jaburo, Surface", "Jaburo, Underground", "California Base", "Hidden Base, Africa", "Federation MS Range, S. America", "Gobi Desert", "Ahaggar Mountains"]
P["ba_bank00"] = {"tb_map_%02d" % (i + 1): (t, dict(align="l")) for i, t in enumerate(MAPS)}
RANK = dict(gocho="Corporal", gunso="Sergeant", socho="Sgt. Major", jyuni="Warrant Off.", shoi="Ensign", chui="Lieutenant", taii="Captain", shosa="Major", chusa="Lt. Colonel", taisa="Colonel")
P["tb_misn"] = {"tb_class_" + k: (v, dict(align="l")) for k, v in RANK.items()}
P["ps_komoku1"] = {"km_renpo": ("Federation /", dict(align="l")), "km_zeon": ("Zeon /", dict(align="l")),
 **{"km_k_" + k: v for k, v in dict(gocyo="CPL", gunso="SGT", socyo="SGM", jyuni="W.O.", shoi="ENS", chui="LT", taii="CPT", shosa="MAJ", chusa="LTC", taisa="COL").items()}}
P["sf_forcenm"] = {"f_del_msg01": "Delete this file?", "f_del_msg02": "", "f_del_hai": yes, "f_del_iie": no}
RW = [0, 2, 3, 4, 5, 8, 9, 10, 11, 12]
exp = ["Forward / Back", "Defense", "Thruster", "Melee", "Shoot", "Lock-on On / Off", "Change Formation", "Heavy Attack", "Sub-weapon", "Special Attack"]
P["kc_01"] = {"kc_p1_btnexpall": (exp, dict(align="r", rows=RW)), "kc_p2_btnexp_all": (exp, dict(align="l", rows=RW))}
P["kc_02"] = {}
b01 = ["Turn Left / Right", "Strafe Left", "Strafe Right"]
b02 = ["Strafe Left / Right", "Turn Left", "Turn Right"]
v = {"nmr": ["Change View", "Switch Camera", "Change Lock-on Target", "Look (Normal)"], "rev": ["Change View", "Switch Camera", "Change Lock-on Target", "Look (Reverse)"],
     "nmr_c": ["Switch Camera", "Change View", "Look (Normal)", "Change Lock-on Target"], "rev_c": ["Switch Camera", "Change View", "Look (Reverse)", "Change Lock-on Target"]}
for p, a in (("p1", "r"), ("p2", "l")):
    P["kc_02"].update({"kc_%s_btnexp01" % p: (b01, dict(align=a, rows=[0, 5, 6])), "kc_%s_btnexp02" % p: (b02, dict(align=a, rows=[0, 5, 6])), **{"kc_%s_btnexp_v_%s" % (p, k): (t, dict(align=a, rows=[0, 1, 2, 3])) for k, t in v.items()}})
P["kc_btn_list"] = {"kc_btn_list_02": (["Left Stick", "Right Stick"], dict(align="l", x0=23))}
m = {"mvlst_01_op": "Opening", "mvlst_02_nel_efsf": "About the Unit", "mvlst_06_yuki_zeon": "About the Unit", "mvlst_02_nel10": "On the Grassland", "mvlst_03_ani08": "Under Repair!",
 "mvlst_04_rchl09": "A Busy Woman", "mvlst_05_ed_e2": "What the Women Say", "mvlst_06_yuki10": "Moral Support", "mvlst_07_may07": "A Little Favor?", "mvlst_08_jane09": "Her Situation",
 "mvlst_05_rebi01": "General Revil 1", "mvlst_05_rebi02": "General Revil 2", "mvlst_05_amro01": "Amuro 1", "mvlst_05_amro02": "Amuro 2", "mvlst_05_cris": "Chris", "mvlst_05_siro": "Shiro",
 "mvlst_05_eigr": "Eiger", "mvlst_05_cowe01": "Kowen 1", "mvlst_05_ed_e1": "Kowen 2", "mvlst_09_wave01": "Zeon Soldier 1", "mvlst_09_wave02": "Zeon Soldier 2", "mvlst_09_garu01": "Garma",
 "mvlst_09_gire01": "Gihren 1", "mvlst_09_gire02": "Gihren 2", "mvlst_09_ed_z1": "Douglas", "mvlst_09_ed_z2": "The Battles After"}
for i in range(1, 8): m["mvlst_03_ani%02d" % i] = "Annie %d" % i
for i in range(1, 10): m["mvlst_02_nel%02d" % i] = "Noel %d" % i; m["mvlst_06_yuki%02d" % i] = "Yuki %d" % i
for i in range(1, 9): m["mvlst_04_rchl%02d" % i] = "Rachel %d" % i; m["mvlst_08_jane%02d" % i] = "Jane %d" % i
for i in range(1, 7): m["mvlst_07_may%02d" % i] = "May %d" % i
for i in range(1, 4): m["mvlst_09_cher%02d" % i] = "Char %d" % i
P["mv_komk01"] = m
P["bgm_list"] = {"bgm_othr_lst01": "Dashing Char", "bgm_othr_lst02": "The Long Sleep", "bgm_othr_lst03": "Imaginary Sky", "bgm_othr_lst05": "From \"The 08th MS Team\""}
P["vs1_p1p2"] = {"msg_ms": ("MS", dict(align="l")), "msg_buki": ("Arms", dict(align="l")), "msg_butai": ("Unit", dict(align="l")), "msg_wosentaku": ("select", dict(align="l"))}
U = dict(whtbase="White Base Team", bluepltn="Blue Reaper Team", whtdingo="White Dingo Team", g4="G-4 Unit", albion="Albion Team", ranbaral="Ramba Ral Team", blck3star_="Black Tri-Stars",
 madanglr="Mad Angler Squadron", kouya="Desert Lightning Team", sycrps="Cyclops Team", kinbrdbase="Kimbareid Base Team"); U["08thpltn"] = "08th MS Team"
P["vs1_set_unit"] = {"avg_unt_" + k: (t, dict(align="l")) for k, t in U.items()}
P["vs1_wpname"] = {"msg_ichibutai": ("Only one per unit", dict(align="l"))}
P["bfd_title01"] = dict(bfd_p_ca_base="California Base", bfd_p_kohan="Lakeside", bfd_p_e_rlybase="Fed. Relay Base", bfd_p_haikyocity="Ruined City", bfd_p_z_shabaku="Zeon Firing Range",
 bfd_p_himaraya="Himalaya Mtns.", bfd_p_hokyokubase="North Pole Base", bfd_p_toritnbase="Torrington Base", bfd_p_jaburo_gd="Jaburo, Surface", bfd_p_jaburo_udgd="Jaburo, Underground",
 bfd_p_kozan_ato="Abandoned Mine", bfd_p_ms_enshujyo="MS Range", bfd_p_gobidsrt="Gobi Desert", bfd_p_ahagal="Ahaggar Mountains", bfd_p_random="Random")
P["mss_ms_ksiki"] = {"mss_msg_tokushu": (["This is a special mobile suit:", "only one can be used per unit."], dict(align="l"))}
P["msslct01"] = {"mss_ms_shutugeki": "SORTIE"}
P["aftr_ed_01"] = {(0, 0, 512, 256): ["The fighting does not end here...", "Powerful mobile suits you have yet to obtain", "and new \"IF\" missions are waiting for you.",
 "The real battle starts now.", "We wish you the best of luck!", "Congratulations! You have completed every mission.", "But if you try the missions you have cleared again",
 "with the skills you have honed,", "all sorts of things may turn out differently...", "Aim to be a true ace pilot!"]}
P["ex_missn"] = {(0, 0, 300, 71): (["Federation mock battle using GMs", "Protect the downed Midea transport", "and wipe out the attackers", "Destroy the stranded Big Tray"], dict(align="l", x0=15)),
 (0, 74, 124, 54): (["MS Range", "Gobi Desert", "Ahaggar Mtns."], dict(align="l"))}
S = {
 "map01_e12": ("Diversion", "Leave the combat area after a set time"), "map01_e22": ("Investigation", "Shoot down the unidentified weapon"),
 "map02_e12": ("Escort", "Protect the Big Tray, wipe out the enemy"), "map03_e12": ("Sweep", "Wipe out the enemy mobile suits"),
 "map04_e12": ("Shootdown", "Shoot down the passing Gaw carriers"), "map04_e22": ("Capture", "Down the unidentified weapon, wipe out the enemy"),
 "map05_e12": ("Search", "Find friendly forces, help them leave the zone"), "map06_e12": ("Escort", "Protect the Alex, wipe out the enemy"),
 "map07_e12": ("Defense", "Defend the nuclear storage, wipe out the enemy"), "map08_e12": ("Interception", "Hold the underground entrance, wipe out the enemy"),
 "map09_e12": ("Defense", "Hold the armored hatch, wipe out the enemy"), "map10_e12": ("Launch Prevention", "Stop the Zanzibar: destroy only its bridge"),
 "map10_e22": ("Sweep", "Retake the base, sweep out the enemy"), "map11_e12": ("Sweep", "Destroy the supplies and the Gallop"),
 "map01_z12": ("Shootdown", "Shoot down the passing Midea transports"), "map02_z12": ("Assault", "Destroy the Big Tray"),
 "map03_z12": ("Support", "Leave the combat area after a set time"), "map04_z12": ("Escort", "Help the Gaw carriers get through"),
 "map04_z22": ("Rescue", "Retake the Apsaras, wipe out the enemy"), "map05_z12": ("Pursuit", "Stop the leak: find and destroy the TARGET"),
 "map06_z12": ("Assault", "Destroy the new enemy mobile suit"), "map07_z12": ("Base Capture", "Wipe out the defenders, take the base"),
 "map08_z12": ("Assault", "Find and destroy the underground entrance"), "map08_z22": ("Sabotage", "Destroy all pillboxes and gun turrets"),
 "map09_z12": ("Infiltration", "Destroy the armored hatch"), "map10_z12": ("Defense", "Support the Zanzibar's launch"),
 "map10_z22": ("Last Stand", "Wipe out the enemy"), "map11_z12": ("Defense", "Protect the supplies and the Gallop"),
 "map12_v12": ("Mock Battle", "Destroy the enemy leader or score 300 points"), "map13_v12": ("Battle of Attrition", "Sweep out the enemy"),
 "map14_v12": ("Assault", "Destroy the Big Tray, then leave the area")}
SOPERE = {k: {"sope_t06": [None, a, None, b]} for k, (a, b) in S.items()}
TI, LT, TC, ST = "Titanium alloy", "Luna Titanium alloy", "Titanium-ceramic composite", "Super-hard steel alloy"
G = {
 "e01": ("18.0 m", "41.2 t", "1,250 kW", "55,500 kg", TI, "A mass-produced mobile suit developed from the Gundam's combat data. Versatile and easy to build, it led to many variations."),
 "e02": ("15.6 m", "56.0 t", "878 kW", "88,000 kg", LT, "A long-range support mobile suit designed under Operation V, the Federation Forces' first mobile suit program. Much like a powerful tank, it moves on caterpillar treads."),
 "e03": ("18.0 m", "44.7 t", "1,250 kW", "60,000 kg", TC, "A late-production GM variant, sent first to harsh cold regions such as the North Pole Base. Being a late model, its basic performance is up across the board compared with the normal GM."),
 "e04": ("18.0 m", "53.8 t", "1,150 kW", "49,000 kg", LT, "An early mass-produced GM developed for land combat. Built only for use on the ground, it performs slightly better than the normal GM under gravity."),
 "e05": ("17.5 m", "51.0 t", "1,380 kW", "51,800 kg", LT, "A mid-range support mobile suit designed under Operation V, the Federation Forces' first mobile suit program. Heavy armor and armament make it a little less mobile."),
 "e06": ("18.0 m", "43.4 t", "1,380 kW", "55,500 kg", LT, "The core of Operation V, the Federation Forces' first mobile suit program. A superb all-purpose mobile suit: beam weapons give it great firepower, and it is agile and strong in melee."),
 "e07": ("18.5 m", "45.0 t", "1,390 kW", "102,000 kg", TC, "The finest custom GM, with more armor and thrust for veteran pilots. It carries a powerful long-range beam rifle and, as its name says, specializes in sniping."),
 "e08": ("18.2 m", "52.8 t", "1,350 kW", "52,000 kg", LT, "An early mass-produced Gundam for land combat. As it was meant only for the ground, it has a good range of cheap, easy-to-use live-ammo weapons, which is rare for a Gundam."),
 "e09": ("18.0 m", "51.5 t", "1,380 kW", "53,000 kg", LT, "A special machine of the 08th MS Team, Kojima Battalion, Far East Army. A ground-type Gundam damaged in battle was fully tuned up for the team leader, with a new look and new fixed weapons."),
 "e10": ("18.0 m", "52.8 t", "1,350 kW", "52,000 kg", LT, "A test machine with EXAM, an operating system made to fight Newtypes. Based on the ground-type Gundam, it performs superbly, but much about EXAM is a mystery and it must be used with care."),
 "e11": ("18.0 m", "40.0 t", "1,420 kW", "174,000 kg", LT, "A Gundam developed solely for Amuro Ray, who is rumored to be a Newtype. An extremely advanced machine with the Federation's latest technology, such as a panoramic monitor and magnet coating."),
 "e12": ("18.0 m", "84.8 t", "1,480 kW", "70,500 kg", LT, "A Gundam designed as an all-round upgrade of the RX-78. Cannons were added to both shoulders in case the beam rifle runs out of energy, and a large backpack makes up for the lost mobility."),
 "e13": ("18.0 m", "39.7 t", "1,790 kW", "108,000 kg", LT, "Unit 1 of the Gundam Development Project after the One Year War. A state-of-the-art machine with an E-pac beam rifle and a shield with anti-beam coating."),
 "z01": ("17.5 m", "56.2 t", "976 kW", "43,300 kg", ST, "Zeon's main all-purpose mobile suit since the early days of the war. A masterpiece with many weapons and variations, it could be called the symbol of Zeon."),
 "z02": ("18.2 m", "58.5 t", "1,034 kW", "40,700 kg", ST, "The successor to the Zaku II, developed for ground combat. It has many melee weapons, such as the heat rod and heat sword, and better armor and mobility."),
 "z03": ("17.5 m", "56.2 t", "976 kW", "79,500 kg", TC, "Developed last of the many Zaku II types. With more verniers and larger thrusters it is more mobile and can even hover for a short time. It also reacts faster, making it a well-balanced machine."),
 "z04": ("18.2 m", "58.5 t", "1,034 kW", "40,700 kg", ST, "A custom machine that fixes the MS-07B's problems with a heat wire, a smaller heat rod, and an optional gatling gun. Unrivaled in melee combat."),
 "z05": ("18.6 m", "62.6 t", "1,269 kW", "58,200 kg", ST, "A mass-produced mobile suit for land combat. Despite its heavy armor, its thermonuclear hover unit lets it move at high speed. It was Zeon's mainstay in the later part of the war."),
 "z06": ("18.5 m", "44.8 t", "1,199 kW", "47,200 kg", ST, "A Dom variant specialized for the tropics. It has the fast-firing, durable Raketen Bazooka and dust filters on its hover intakes, and performs slightly better than the normal Dom."),
 "z07": ("17.2 m", "59.4 t", "unknown", "unknown", ST, "A melee mobile suit. This test machine is based on the Efreet and carries EXAM, an operating system made to fight Newtypes. It has added fixed heavy weapons and two large heat swords."),
 "z08": ("18.3 m", "82.4 t", "1,740 kW", "121,000 kg", TC, "An amphibious machine with heavy armor that withstands high water pressure, and Zeon's first mobile suit with mega particle cannons. It is at its best where there is water, not on land."),
 "z09": ("18.4 m", "65.1 t", "2,480 kW", "83,000 kg", TC, "An amphibious mobile suit that also moves well on land. With melee claws and mega particle cannons in its arms, it is a well-balanced amphibious machine."),
 "z10": ("19.2 m", "91.6 t", "1,870 kW", "109,600 kg", ST, "An amphibious mobile suit that shares parts with the Zaku II to make it easier to build and maintain. Used mainly by special operations units."),
 "z11": ("17.5 m", "65.0 t", "899 kW", "40,700 kg", ST, "The first combat mobile suit in human history. It lost its place as the main machine to the Zaku II, but rear and supply units kept using it. Commonly known as the \"old Zaku.\""),
 "z12": ("17.5 m", "56.2 t", "976 kW", "48,500 kg", ST, "A custom Zaku II for commanders with 30% more thrust. Famous as the favorite machine of Char Aznable, known as the \"Red Comet.\""),
 "z13": ("18.4 m", "65.1 t", "2,480 kW", "83,000 kg", TC, "A custom Z'Gok for commanders, mainly with improved mobility. Char Aznable, the Red Comet, used it to infiltrate Jaburo."),
 "z14": ("17.5 m", "56.2 t", "976 kW", "51,600 kg", ST, "A special Zaku II F type tuned up for Colonel Garma Zabi. Its most striking feature is the four 40 mm vulcan guns in its head. Under gravity it moves almost as well as the J type."),
 "z15": ("15.4 m", "54.5 t", "2,735 kW", "86,000 kg", TC, "A full redesign of the Gogg. It improves on the Gogg's poor mobility on land, and on its speed and range in water, but the strong armor that was the Gogg's merit is much weaker."),
 "z16": ("23.9 m", "167.6 t", "3,849 kW", "253,000 kg", TC, "A large amphibious mobile suit. With no fewer than nine mega particle cannons, its firepower is overwhelming. In some ways it is closer to a mobile armor."),
 "z17": ("18.4 m", "69.5 t", "2,570 kW", "112,000 kg", TC, "A Z'Gok improved under the United Maintenance Plan. Melee, thrust, mega particle cannon output: everything is better. Used mainly by team leaders on special missions."),
 "z18": ("27.0 m", "75.0 t", "1,080 kW", "61,800 kg", ST, "Specialized in long-range support, it is half a mobile gun battery. Large, yet very mobile thanks to its thermonuclear hover system. The main gun is hard to use up close, but its power is immense."),
 "z19": ("19.2 m", "42.1 t", "1,440 kW", "61,500 kg", ST, "A masterpiece from the end of the One Year War, Zeon's main machine for the final battle. This is a field-modified Gelgoog refitted for land combat, with a beam naginata instead of heat weapons."),
 "z20": ("17.7 m", "43.5 t", "1,550 kW", "159,000 kg", TC, "A prototype assault mobile suit. A high-performance machine with powerful thrusters and many weapons of its own, it gives up armor for the mobility to strike once and get away.")}
