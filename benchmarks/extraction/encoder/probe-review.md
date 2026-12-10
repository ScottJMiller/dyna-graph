# Bounded span diagnostic — frozen pre-run review

Auxiliary span labels are provisional diagnostic annotations, frozen before inference.
They do not change the accepted complete-claim gold. No held-out material is used.

Equipment includes explicit named devices and generic device/system noun phrases; no inferred entities.
Material means composition substances, including mentions under negation; food is not composition material here.
Temperature means each explicit number/unit mention, keeping each Celsius/Fahrenheit alternative separate.
Action means positive operational verb phrases with their objects; modal/negation words and reporting/study verbs are excluded.
Temperature-maintenance states are not operational actions. These boundary conventions need human review.
Repeated mentions are distinct offsets. Absence is an explicit negative task. No automatic truth or ownership follows from a span.

## gen-dev-material-template

Module Alder is made of steel.

- equipment: 'Module Alder' [0, 12)
- material: 'steel' [24, 29)
- temperature: (none)
- action: (none)

## gen-dev-two-materials-template

Module Alder is made of steel. Module Birch is made of ceramic.

- equipment: 'Module Alder' [0, 12); 'Module Birch' [31, 43)
- material: 'steel' [24, 29); 'ceramic' [55, 62)
- temperature: (none)
- action: (none)

## gen-dev-bound-template

When the state is active, Module Alder must remain at or below 40 C.

- equipment: 'Module Alder' [26, 38)
- material: (none)
- temperature: '40 C' [63, 67)
- action: (none)

## gen-dev-prohibition-template

Module Alder must not be opened.

- equipment: 'Module Alder' [0, 12)
- material: (none)
- temperature: (none)
- action: 'be opened' [22, 31)

## gen-dev-mixed-template

When the state is active, Module Alder must remain at or below 40 C. Module Alder must not be opened.

- equipment: 'Module Alder' [26, 38); 'Module Alder' [69, 81)
- material: (none)
- temperature: '40 C' [63, 67)
- action: 'be opened' [91, 100)

## gen-dev-signed-decimal-template

When the state is idle, Module Birch must remain at or below -2.5 C.

- equipment: 'Module Birch' [24, 36)
- material: (none)
- temperature: '-2.5 C' [61, 67)
- action: (none)

## gen-dev-paraphrase-consists

Module Alder consists of steel.

- equipment: 'Module Alder' [0, 12)
- material: 'steel' [25, 30)
- temperature: (none)
- action: (none)

## gen-dev-conditional-action

If the state is active, Operator Mina must inspect Module Alder.

- equipment: 'Module Alder' [51, 63)
- material: (none)
- temperature: (none)
- action: 'inspect Module Alder' [43, 63)

## gen-dev-condition-any

When the state is active or the status is ready, Operator Mina must inspect Module Alder.

- equipment: 'Module Alder' [76, 88)
- material: (none)
- temperature: (none)
- action: 'inspect Module Alder' [68, 88)

## gen-dev-temporal-before

Operator Mina must inspect Module Alder before opening Module Alder.

- equipment: 'Module Alder' [27, 39); 'Module Alder' [55, 67)
- material: (none)
- temperature: (none)
- action: 'inspect Module Alder' [19, 39); 'opening Module Alder' [47, 67)

## gen-dev-unknown-proper-name

Unknown Sensor is made of steel.

- equipment: 'Unknown Sensor' [0, 14)
- material: 'steel' [26, 31)
- temperature: (none)
- action: (none)

## gen-dev-negated-material

Module Alder is not made of lead.

- equipment: 'Module Alder' [0, 12)
- material: 'lead' [28, 32)
- temperature: (none)
- action: (none)

## ex2-document-osha-00

(1) Preparation for shutdown. Before an authorized or affected employee turns off a machine or equipment, the authorized employee shall have knowledge of the type and magnitude of the energy, the hazards of the energy to be controlled, and the method or means to control the energy.

- equipment: 'machine' [84, 91); 'equipment' [95, 104)
- material: (none)
- temperature: (none)
- action: 'turns off a machine or equipment' [72, 104); 'control the energy' [263, 281)

## ex2-document-fda-00

3-501.14 Cooling. (A) Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be cooled: 1. Within 2 hours from 57ºC (135ºF) to 21ºC (70ºF); P and 2. Within a total of 6 hours from 57ºC (135ºF) to 5ºC (41ºF) or less. P

- equipment: (none)
- material: (none)
- temperature: '57ºC' [110, 114); '135ºF' [116, 121); '21ºC' [126, 130); '70ºF' [132, 136); '57ºC' [179, 183); '135ºF' [185, 190); '5ºC' [195, 198); '41ºF' [200, 204)
- action: 'be cooled' [76, 85)

## ex2-document-niosh-00

Engineering controls reduce user exposures by removing the hazard from the process or by placing a barrier between the hazard and the user. Properly designed, used, and maintained engineering controls protect users effectively without placing primary responsibility of implementation on the user. For example, acceptable room ventilation should help remove particles and maintain a healthy work environment. Based on assessing three makerspaces at a university, Secondo et al. [2020] recommended a minimum of six air changes per hour (ACH) within the makerspace and/or using a portable HEPA (high efficiency particulate air) filter to lower ultrafine particle concentrations during printer operation. A study by Viitanen et al. [2021] concluded that for regular or long-time use of desktop 3D printers, the general ventilation specification of three ACH was not a sufficient control measure for ultrafine emissions. Some localities may also have specific codes that require mechanical exhaust in addition to room ventilation.

- equipment: 'room ventilation' [321, 337); 'portable HEPA (high efficiency particulate air) filter' [577, 631); 'printer' [682, 689); 'desktop 3D printers' [782, 801); 'general ventilation' [807, 826); 'mechanical exhaust' [974, 992); 'room ventilation' [1008, 1024)
- material: (none)
- temperature: (none)
- action: 'reduce user exposures' [21, 42); 'removing the hazard from the process' [46, 82); 'placing a barrier between the hazard and the user' [89, 138); 'protect users effectively' [201, 226); 'remove particles' [350, 366); 'maintain a healthy work environment' [371, 406); 'using a portable HEPA (high efficiency particulate air) filter' [569, 631); 'lower ultrafine particle concentrations' [635, 674)

