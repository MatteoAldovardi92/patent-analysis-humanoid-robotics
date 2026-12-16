# Step 0 V2 Recall & Precision Gap Diagnostics (`PROD`)

- **Baseline Query v1.2 (`2000–2025`, `strict_pi=True`):** `3,801` families (`{'cpc_branch': 2965, 'ipc_branch': 4189, 'both': 2926, 'ipc_only': 1263, 'total_unfiltered_years': 4228, 'total_in_window': 3801, 'truncated_count': 1701, 'strict_pi': 1}`)

## 1. Frontier Player Recall Audit (`2000–2025`)

| player | total_patstat_fams | robotics_fams | in_v12 | missed_robotics |
| :--- | :--- | :--- | :--- | :--- |
| TESLA | 1300 | 57 | 0 | 57 |
| AGILITY ROBOTICS | 31 | 30 | 0 | 30 |
| BOSTON DYNAMICS | 217 | 207 | 3 | 204 |
| UNITREE | 37 | 26 | 3 | 23 |
| FIGURE AI | 52 | 52 | 51 | 1 |
| APPTRONIK | 16 | 15 | 7 | 8 |
| SANCTUARY | 105 | 86 | 4 | 82 |
| 1X / HALODI | 14 | 2 | 0 | 2 |
| FOURIER | 772 | 205 | 93 | 112 |
| UBTECH | 3068 | 1577 | 119 | 1458 |

### Sample Missed Robotics Families by Frontier Player

**TESLA** (`57` missed robotics families; showing up to 6):
- `39643248` (`US7404720B1`): AN ELECTRO MECHANICAL CONNECTOR FOR USE IN ELECTRICAL APPLICATIONS
- `39942234` (`DE102007033363B4`): Process to apply a self-adhesive seal to an automotive roof for a sliding hatch using industrial robot
- `46752562` (`US9250020B2`): Active louver system for controlled airflow in a multi-function automotive radiator and condenser system
- `47173086` (`DE102011050751B4`): Robot-guided applicator device for attaching circulating sealing profile at door of motor car, has front and rear roller
- `47470881` (`US8353545B1`): Compact energy absorbing vehicle crash structure
- `47909677` (`US8539990B2`): Vehicle port door with wirelessly actuated unlatching assembly

**AGILITY ROBOTICS** (`30` missed robotics families; showing up to 6):
- `72238658` (`EP3931068A1`): METHOD AND SYSTEM FOR IMPROVING LEGGED LOCOMOTION IN A ROBOT
- `73051200` (`EP3966091A1`): METHODS AND APPARATUS FOR RELEASABLY SECURING A ROBOT IN A DELIVERY VEHICLE
- `73051224` (`EP3966109B1`): SYSTEMS AND METHODS FOR MIXED-USE DELIVERY OF PEOPLE AND PACKAGES USING AUTONOMOUS VEHICLES AND MACHINES
- `74571165` (`US11892288B2`): A TRANSMISSION, AND RELATED SYSTEMS AND METHODS
- `84690573` (`US2024294221A1`): LEG AND FOOT CONFIGURATION FOR SPRING-FREE LEGGED LOCOMOTION
- `87315079` (`US11707852B1`): Grippers for robotic manipulation of objects and related technology

**BOSTON DYNAMICS** (`204` missed robotics families; showing up to 6):
- `26975883` (`US6484068B1`): Robot apparatus and method for controlling jumping of robot device
- `35459852` (`US7734375B2`): Robot and robot leg mechanism
- `38052368` (`US7398843B2`): Reconfigurable robot drive
- `42098254` (`US8126592B2`): Actuator system
- `46966722` (`US8849451B2`): Hopping robot
- `50337512` (`US9238967B2`): Environmentally sealed combustion powered linear actuator

**UNITREE** (`23` missed robotics families; showing up to 6):
- `59187792` (`US10940582B2`): Leg power system structure of electrically driven four-legged robot
- `59248868` (`WO2018130154A1`): HIGH POWER MASS DENSITY LINEAR DRIVING DEVICE OF SIMPLIFIED STRUCTURE
- `64946213` (`EP3868524A1`): Robot dual-joint unit as well as foot robot applying robot dual-joint unit and cooperative mechanical arm
- `65963537` (`EP3900894B1`): ROBOT JOINT UNIT WITH HIGH DEGREE OF INTEGRITY AND HIGH PERFORMANCE
- `67008618` (`EP3936420A1`): Robot integrated joint unit and foot type robot applying same
- `82324942` (`US12584539B2`): Integrated articulated power unit and legged robot using the same

**FIGURE AI** (`1` missed robotics families; showing up to 6):
- `100121452` (`US20260168872A1`): REACTION-TYPE TORQUE CELLS

**APPTRONIK** (`8` missed robotics families; showing up to 6):
- `67842451` (`US11035743B2`): Compact, high performance series elastic actuator
- `67845855` (`US12036669B2`): EXOSKELETON DEVICE WITH IMPROVED ACTUATION SYSTEM
- `70462379` (`EP3873705B1`): ROBOTIC MANIPULATOR HAVING A PLURALITY OF SPRING COMPENSATED JOINTS
- `83848863` (`EP4329987A1`): DEPLOYABLE ROBOTIC ARM
- `86731160` (`EP4445480A1`): RADIALLY STACKED ACTUATOR
- `87579019` (`EP4479223A1`): DYNAMIC ROBOT ACTUATOR

**SANCTUARY** (`82` missed robotics families; showing up to 6):
- `71123788` (`US11312012B2`): Software compensated robotics
- `74101829` (`US11848014B2`): Human-machine interfaces and methods which determine intended responses by humans
- `74259873` (`US11691270B2`): Mechanism with three degrees-of-freedom (DOF) output to provide independent control over roll, pitch, and yaw of output 
- `74879959` (`US11461867B2`): Visual Interface And Communications Techniques For Use With Robots
- `75585207` (`US12263590B2`): Machine vision parsing of three-dimensional environments employing neural networks
- `75909249` (`US11639004B2`): Mechanical hand, useful in robotics

**1X / HALODI** (`2` missed robotics families; showing up to 6):
- `58094414` (`EP3583678A1`): HUMAN-LIKE DIRECT DRIVE ROBOT
- `67734652` (`EP4018273A1`): METHOD AND A MEDIUM FOR COGGING COMPENSATING A MOTOR DRIVING SIGNAL

**FOURIER** (`112` missed robotics families; showing up to 6):
- `27676178` (`EP1481165B1`): OSMOTIC ACTUATOR AND ENGINE
- `29286428` (`US8591397B2`): SYSTEM FOR POSITIONING ON A PATIENT AN OBSERVATION AND/OR INTERVENTION DEVICE
- `32893176` (`EP1603477A1`): Medical surgical instrument with display screen has screen mounted on adjustable strut to body of instrument
- `32982406` (`FR2853449A1`): Magnetic actuator, has triggering unit that moves mobile part in manner in which contact surface of mobile part comes in
- `33548339` (`FR2857777A1`): Magnetic actuator, has movable magnetic part with magnets and portions, where consecutive magnets and portions cooperate
- `33548340` (`EP1647034B1`): Magnetic actuator such as micro-actuator, has movable magnetic part with magnetic base piece having mass lower than mass

**UBTECH** (`1458` missed robotics families; showing up to 6):
- `53141703` (`WO2016127283A1`): FASTENER CONNECTOR FOR ENTERTAINMENT ROBOT
- `53558437` (`WO2016165047A1`): ROBOT SYSTEM BASED ON CONTROL OF MOBILE PHONE
- `54214154` (`WO2017008182A1`): CONTROL SYSTEM FOR INTELLIGENT ROBOT
- `54673301` (`EP3165267B1`): Servo of entertainment robot
- `57044117` (`EP3264207B1`): Servo actuator default disconnected ID setting method for servo controlling system
- `57256094` (`EP3248735B1`): JOINT STRUCTURE OF ROBOT

## 2. Exclusive `anthropomorphic` Impact Inside v1.2

- Families in v1.2: `3,801`
- Families in v1.2 **without** `anthropomorphic`: `3,524`
- **Exclusive `anthropomorphic` families (would be dropped):** `277` (7.3%)

### Sample Exclusive `anthropomorphic` Families (first 10):
- `4662028` (`CN1317399A`): Four bar linkage mechanism driving gear for malleolus joint of anthropomorphic robot
- `4662029` (`CN1317400A`): Four bar linkage mechanism driver for hip joint of anthropomorphic robot
- `4677692` (`CN1351923A`): Hip joint driving structure device for anthropomorphic robot
- `4677693` (`CN1351924A`): Ankle joint driving structure device for anthropomorphic robot
- `4752284` (`CN1410234A`): Robot anthropomorphic multi- finger hand device
- `4752686` (`CN1418765A`): Clever hands mechanism of robot
- `9893980` (`EP1437162A2`): Amusement ride apparatus
- `9932470` (`EP1487615A1`): ACTUATOR SYSTEM COMPRISING AN ARTIFICIAL AIR MUSCLE
- `18889272` (`JP3726023B2`): ARTICULATION DEVICE AND ANTHROPOMORPHIC BODY
- `26244512` (`EP1289616B1`): A robotic arm amusement ride

## 3. Untested Candidate Keyword Expansions (Outside v1.2)

| candidate | total_matched | new_outside_v12 |
| :--- | :--- | :--- |
| ZMP / zero moment point (B25J U B62D57/032) | 239 | 144 |
| torso (B62D57/032 only) | 57 | 37 |
| torso (B25J U B62D57/032) | 321 | 259 |
| upper body (B62D57/032 only) | 96 | 56 |
| upper body (B25J U B62D57/032) | 563 | 464 |
| body trunk / trunk (B62D57/032 only) | 359 | 307 |
| dexterous / five-finger hand (B25J) | 935 | 768 |
| human-like / humanlike (B62D57/032 only) | 29 | 10 |
| gait (B62D57/032 only) | 457 | 352 |
| leg joint (B62D57/032 only) | 80 | 59 |

### Sample New Families Added by Each Candidate (up to 5 each)

**ZMP / zero moment point (B25J U B62D57/032)** (`+144` new):
- `18761276` (`EP1348521A1`): REAL TIME OPTIMUM CONTROL METHOD FOR LEG-TYPE ROBOT
- `18826038` (`EP1344611B1`): Motion controller and motion control method for legged walking robot, and robot apparatus
- `18957396` (`US7024276B2`): LEGGED MOBILE ROBOT AND ITS MOTION TEACHING METHOD, AND STORAGE MEDIUM
- `18964432` (`JP2002307339A`): LEG TYPE MOBILE ROBOT AND CONTROL METHOD THEREOF, AND ANKLE STRUCTURE FOR THE SAME
- `18981444` (`EP1398121B1`): DEVICE FOR GENERATING MOTION OF LEGGED MOBILE ROBOT

**torso (B62D57/032 only)** (`+37` new):
- `34823751` (`EP1721710B1`): LEG-EQUIPPED ROBOT AND LEG-EQUIPPED ROBOT WALK CONTROL METHOD
- `35427775` (`US7663332B2`): WALKING ROBOT BY USING PASSIVE CHANGES IN JOINT ANGLES AND CONTROL METHOD THEREOF
- `36000239` (`US2007267994A1`): Legged Robot, Method for Controlling Legged Robot, and Device and Method for Generating Gait Data
- `39199223` (`US7348747B1`): Mobile robot platform
- `41413742` (`US8509948B2`): WALKING ROBOT AND METHOD OF CONTROLLING THE SAME

**torso (B25J U B62D57/032)** (`+259` new):
- `18781781` (`JP2002107396A`): PSEUDO HUMAN BODY AND MEASURING METHOD USING THE SAME
- `19146099` (`JP2003136463A`): MOVABLE PART STRUCTURE OF ROBOT
- `25344202` (`EP1260201B1`): Gait-locomotor apparatus
- `29286622` (`EP1364755B1`): Exoskeleton for the human arm, in particular for space applications
- `29584362` (`WO03099525A2`): DESIGN OF ROBOTIC GAIT REHABILITATION BY OPTIMAL MOTION OF THE HIP

**upper body (B62D57/032 only)** (`+56` new):
- `18981444` (`EP1398121B1`): DEVICE FOR GENERATING MOTION OF LEGGED MOBILE ROBOT
- `19085715` (`EP1433573B1`): FLOOR REACTION DETECTOR OF LEG TYPE WALKING ROBOT
- `19189479` (`EP1475197B1`): GAIT PRODUCING DEVICE FOR LEG TYPE MOVABLE ROBOT, AND CONTROL DEVICE
- `29267632` (`EP1502712B1`): SYSTEM FOR ESTIMATING ATTITUDE OF LEG TYPE MOVING ROBOT ITSELF
- `29267661` (`EP1502711B1`): CONTROL DEVICE OF LEGGED MOBILE ROBOT

**upper body (B25J U B62D57/032)** (`+464` new):
- `4790032` (`CN1429692A`): Tandem-parallel man-shaped robot
- `18824969` (`EP1358971B1`): WALKING ROBOT
- `18981444` (`EP1398121B1`): DEVICE FOR GENERATING MOTION OF LEGGED MOBILE ROBOT
- `19085715` (`EP1433573B1`): FLOOR REACTION DETECTOR OF LEG TYPE WALKING ROBOT
- `19189479` (`EP1475197B1`): GAIT PRODUCING DEVICE FOR LEG TYPE MOVABLE ROBOT, AND CONTROL DEVICE

**body trunk / trunk (B62D57/032 only)** (`+307` new):
- `18591456` (`JP3439172B2`): MOVABLE DEVICE
- `18826038` (`EP1344611B1`): Motion controller and motion control method for legged walking robot, and robot apparatus
- `34823751` (`EP1721710B1`): LEG-EQUIPPED ROBOT AND LEG-EQUIPPED ROBOT WALK CONTROL METHOD
- `35427775` (`US7663332B2`): WALKING ROBOT BY USING PASSIVE CHANGES IN JOINT ANGLES AND CONTROL METHOD THEREOF
- `35962769` (`CN1730340A`): Bionic walking mechanical carrier, recreational vehicle and making and using method thereof

**dexterous / five-finger hand (B25J)** (`+768` new):
- `18615965` (`JP4323056B2`): CONTROLLER FOR MULTI-FINGERED HAND DEVICE
- `18636184` (`US6526669B2`): Apparatus for acquiring human finger manipulation data
- `18642388` (`JP2001280909A`): DEVICE FOR GRASPING MOVEMENT OF THE FIVE FINGERS
- `18841667` (`EP1354670B1`): MULTI-FINGER HAND DEVICE
- `18881007` (`EP1375087B1`): MULTI-FINGER HAND DEVICE

**human-like / humanlike (B62D57/032 only)** (`+10` new):
- `42273835` (`EP2233387A1`): Systems and methods for tracking and balancing robots for imitating motion capture data
- `47744807` (`US2013054021A1`): ROBOTIC CONTROLLER THAT REALIZES HUMAN-LIKE RESPONSES TO UNEXPECTED DISTURBANCES
- `54078380` (`CN104908838B`): Transformed-wheel human-shaped robot with cubic structure
- `62019034` (`US11571806B2`): CONNECTION MECHANISM WITH THREE ROTATIONAL DEGREES OF FREEDOM, ROBOT, ROBOT ARM, AND ROBOT HAND
- `71874074` (`CN111496803A`): Tai Ji pushing hand robot

**gait (B62D57/032 only)** (`+352` new):
- `18981444` (`EP1398121B1`): DEVICE FOR GENERATING MOTION OF LEGGED MOBILE ROBOT
- `19188690` (`EP1466704B1`): DEVICE FOR ABSORBING FLOOR-LANDING SHOCK FOR LEGGED MOBILE ROBOT
- `19188691` (`EP1475191B1`): DEVICE FOR ABSORBING FLOOR-LANDING SHOCK FOR LEGGED MOBILE ROBOT
- `19189478` (`EP1473122B1`): GAIT GENERATION DEVICE FOR LEGGED MOBILE ROBOT
- `19189479` (`EP1475197B1`): GAIT PRODUCING DEVICE FOR LEG TYPE MOVABLE ROBOT, AND CONTROL DEVICE

**leg joint (B62D57/032 only)** (`+59` new):
- `19158763` (`EP1464454B1`): LEG JOINT ASSIST DEVICE FOR LEG TYPE MOVABLE ROBOT
- `19681690` (`WO0211956A1`): MULTIPLE-LEGGED WALKING APPARATUS
- `35962743` (`CN1730309A`): Control device for realizing walking and turning of foot type robot
- `36036212` (`EP1808276B1`): LEG BODY JOINT ASSIST DEVICE FOR LEG TYPE MOBILE ROBOT
- `36089973` (`EP1820612B1`): LEG JOINT ASSISTING DEVICE OF LEG TYPE MOBILE ROBOT

## 4. Keyword-Only Matches Outside `B25J` / `B62D57/032`

- Total in-window families matching v1.2 keywords **outside** `B25J` & `B62D57/032`: **`2,883`**

### Top 20 CPC4 Subclasses Among Outside-Class Keyword Matches

| cpc4 | families |
| :--- | :--- |
| G06F | 384 |
| G06N | 230 |
| G06T | 191 |
| G06V | 168 |
| G05B | 148 |
| G05D | 148 |
| G09B | 132 |
| G10L | 116 |
| A61B | 98 |
| Y02T | 84 |
| A63B | 84 |
| A63H | 79 |
| Y02P | 72 |
| A61H | 72 |
| G06Q | 69 |
| B62D | 67 |
| B60W | 61 |
| G01C | 60 |
| G01M | 58 |
| H04N | 53 |

### Sample Outside-Class Keyword Matches (first 10):
- `3588148` (`AT409712B`): Two-legged student seat
- `7626878` (`DE10000352A1`): Layered storage tank with multiple feed pipe outlets joins horizontal leg of superposed angle outlets to pipe and vertic
- `7628478` (`DE10002814A1`): Arrangement for detecting measurement values for human bipedal locomotion has stride length and standing time measuremen
- `7648454` (`DE10033530B4`): Plug-up structural system of cross-linked beams uses angle profiles as beams to form parallelograms from facing leg side
- `7659181` (`EP1325294B1`): MEMBRANE PRESSURE MONITOR SENSOR COMPRISING A SEAL WITH A COUNTER-DEFORMATION SPRING WASHER
- `7664624` (`DE10058539A1`): Installation tool is for rotary spring of two-legged type for device for stroke adjustment of gas exchange valve in cyli
- `7677690` (`EP1241086A2`): TWO LEGGED SUPPORT BASE FOR TWO-WHEELED VEHICLE
- `7683937` (`EP1256689B1`): Stop joint for the rabbet of a door or a window or the like
- `7701167` (`EP1432968B1`): Determining dynamic sitting comfort rating of vehicle seat padding, using surface integral of frequency response derived
- `7703132` (`DE10151788A1`): Hoist possessing tensioning jack with block, two-legged block with feet in hollows, half-roller head with hollow cover, 
