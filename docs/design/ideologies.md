# The Fourteen Ideologies

HOI4 ideologies are global. These fourteen replace the vanilla four for every country. Bulgaria's
parties, leaders and paths are specified here in full; other countries map their 1954 governments onto
the same set (table at the end).

For each ideology: key and colour, sub-ideologies, the Bulgarian vehicle and leaders, how it gains and
loses popularity, how it reaches power, its focus branch, signature events, foreign policy, and endings.
Branch sizes are targets for Phase 4 (roughly 60–90 focuses per path including shared sub-branches).

Colour values are starting points, tuned in Phase 2 for contrast on the map and the pie chart.

## Summary table

| # | Key | Name | Colour | Bulgarian vehicle (1954) | Seats |
|---|---|---|---|---|---|
| 1 | `BUR_royalist` | Royal Authoritarianism | Deep purple (90, 25, 110) | Crown Bloc | 28 |
| 2 | `BUR_constitutionalist` | Constitutional Monarchism | Crown gold (205, 165, 45) | Tarnovo Constitutional Union | 24 |
| 3 | `BUR_liberal` | Liberal Democracy | Sky blue (75, 145, 225) | Democratic Party; Union for Rights and Equality | 26 + 4 |
| 4 | `BUR_socdem` | Social Democracy | Rose (225, 70, 100) | Social Democratic Party | 22 |
| 5 | `BUR_agrarian` | Agrarianism | Orange (240, 140, 25) | BANU–Pladne; BANU–Vrabcha | 44 + 34 |
| 6 | `BUR_marxist` | Marxism-Leninism | Red (195, 10, 10) | United Labour Front (Muscovite majority) | 18 |
| 7 | `BUR_natcom` | National Communism | Maroon (115, 15, 35) | Home communists (inside the ULF; Kostov in prison) | — |
| 8 | `BUR_libsoc` | Libertarian Socialism | Charcoal (45, 45, 45) | Free Cooperatives; Anarchist Federation | — |
| 9 | `BUR_chrdem` | Christian Democracy | Teal (0, 135, 135) | Christian Democratic Union | 10 |
| 10 | `BUR_junta` | Military Junta | Olive (105, 115, 50) | Military League (secret) | — |
| 11 | `BUR_natcon` | National Conservatism | Navy (25, 45, 115) | National Union | 20 |
| 12 | `BUR_fascist` | Fascism | Dark brown (85, 55, 25) | The Legion (banned) | — |
| 13 | `BUR_technocrat` | Technocracy | Silver (155, 155, 165) | Zveno Circle | 6 |
| 14 | `BUR_federalist` | Federalism ("Balkan Federalism" in Bulgaria) | Green (40, 150, 75) | Balkan Union | 4 |

Starting popularity in Bulgaria (sums to 100; tuned in Phase 2): Agrarian 29, Royalist 12,
Constitutionalist 11, Liberal 10, Social Democrat 9, Marxist-Leninist 7, National Conservative 8,
Christian Democrat 4, National Communist 3, Technocrat 2, Federalist 2, Libertarian Socialist 1,
Fascist 1, Junta 1. Ruling party at start: Royal Authoritarianism (Boris III; then the Regency Council).

## Form of state compatibility

✓ natural · ○ possible with a specific event chain · ✗ impossible

| Ideology | Abs. Mon. | Const. Mon. | Parl. Rep. | Pres. Rep. | People's Rep. | Mil. Regime | Council Fed. | Fed. Member |
|---|---|---|---|---|---|---|---|---|
| Royal Authoritarianism | ✓ | ○ | ✗ | ✗ | ✗ | ○ | ✗ | ✗ |
| Constitutional Monarchism | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ○ |
| Liberal Democracy | ✗ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✓ |
| Social Democracy | ✗ | ✓ | ✓ | ○ | ✗ | ✗ | ○ | ✓ |
| Agrarianism | ○ | ✓ | ✓ | ○ | ✗ | ✗ | ○ | ✓ |
| Marxism-Leninism | ✗ | ✗ | ✗ | ✗ | ✓ | ○ | ✗ | ○ |
| National Communism | ✗ | ✗ | ✗ | ✗ | ✓ | ○ | ✗ | ✓ |
| Libertarian Socialism | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ○ |
| Christian Democracy | ✗ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✓ |
| Military Junta | ○ | ✗ | ✗ | ○ | ✗ | ✓ | ✗ | ✗ |
| National Conservatism | ✓ | ✓ | ○ | ✓ | ✗ | ○ | ✗ | ✗ |
| Fascism | ○ | ✗ | ✗ | ✓ | ✗ | ✓ | ✗ | ✗ |
| Technocracy | ○ | ✓ | ✓ | ✓ | ○ | ✓ | ✗ | ✓ |
| Federalism | ✗ | ○ | ✓ | ✓ | ○ | ✗ | ○ | ✓ |

## Shared structure of every path tree

Each path tree (loaded with `load_focus_tree` at the Settlement or at a later regime change) contains:
1. **The path's own political branch** (30–45 focuses): consolidation, the path's signature reforms,
   its internal factional fight, its sub-ideology choice, its crises.
2. **Shared branches adapted to the path** (shared focuses with path-specific variants): Economy and
   Reconstruction, Army and the Armistice, Foreign Policy (East, West, Non-aligned, Balkans), Society
   (Church, minorities, education, women's rights), Intelligence.
3. **Era gates:** Era III and IV focuses unlock by date and story flags, so each path tree grows with
   the campaign instead of ending in 1962.

Transitions between paths (elections, coups, splits) keep completed shared focuses
(`keep_completed = yes`) and swap the political branch.

**Nuclear variants (D-017).** Paths with threshold access (Royal Authoritarianism, Military Junta,
National Conservatism, National Communism, Technocracy, Fascism) get a late-game nuclear sub-branch
ending at threshold capability. Only the extreme sub-ideologies (Colonels' Regime, Authoritarian
Nationalism, Patriotic Socialism, every Fascist sub-ideology) can go on to a device, and each of their
endings has a nuclear variant whose epilogue counts the price.

---

## 1. Royal Authoritarianism — `BUR_royalist`

**Idea.** The Crown above parties. Boris's pre-war partyless regime, adapted to an armed neutral state:
the Tsar (or his regent) appoints ministers, the Assembly is consulted or suspended, order and
continuity outrank procedure.

**Sub-ideologies:** `BUR_partyless_regime` (Partyless Regime: Boris's model, ministers above parties),
`BUR_tsarist_autocracy` (Tsarist Autocracy: rule by decree), `BUR_paternal_monarchy` (Paternal
Monarchy: welfare and order from the throne), `BUR_corporate_monarchy` (Corporate Monarchy: estates
and corporatist chambers replace parties).

**Vehicle and leaders.** Crown Bloc (Mutafov); Kantardzhiev as regent or prime minister; Simeon II
after his majority (as sovereign, through public acts only); Danailov as the sword.

**Popularity drivers.** Royal Prestige; Public Unrest (fear of chaos helps); Army Loyalty; national
humiliation (helps, by rallying to the throne); exposure of the Rila Fund or the death (collapse).

**Routes to power.** Ruling at start through the regency. Kept by: suspending the Assembly ("the Crown
Decree"), a palace coup by Kantardzhiev, Simeon ruling by decree after his majority, or a junta
handing power back to the throne.

**Branch.** The Crown Decree; the Council of State; the Royal Concord (a non-party front); the
Corporate Chambers; Simeon's education and the court; managing the Rila Fund; dynastic diplomacy
(Savoy, Spanish Bourbons, Greek and Romanian royals in exile); the succession question.

**Signature events.** The Oath without an Assembly; Kantardzhiev's offer; the Exarch's warning; a
regent's last order.

**Foreign policy.** Armed neutrality; balance between blocs; quiet dynastic and Vatican diplomacy;
prestige projects; buying weapons from both sides.

**Endings.** *The Iron Throne* (a stable, brittle autocracy reaches 1976 with no answer to the question
of what comes after); *The Gift of the Crown* (the sovereign dismantles the authoritarian state from the
top and hands power to an elected assembly); *The Last Decree* (overthrown; the dynasty in exile).

## 2. Constitutional Monarchism — `BUR_constitutionalist`

**Idea.** Restore the Tarnovo Constitution of 1879 in letter and spirit. The Tsar reigns; the Assembly
governs; the Crown is a symbol of continuity and neutrality.

**Sub-ideologies:** `BUR_tarnovo_constitutionalism` (strict 1879), `BUR_parliamentary_monarchism`
(Westminster model, a ceremonial Crown), `BUR_conservative_monarchism` (strong Crown reserve powers),
`BUR_dynastic_legitimism` (the dynasty first, the constitution as its shield).

**Vehicle and leaders.** Tarnovo Constitutional Union (Gendov); Peshev as guardian of procedure; a
Constitutional Monarchy can be governed by Liberal, Agrarian, Social Democratic or Christian Democratic
coalitions, while the Tarnovo Union itself governs only when it leads a coalition.

**Popularity drivers.** Respect for procedure in the regency; Royal Prestige combined with low
Corruption; Western Influence (moderate); fear of both left and army.

**Routes to power.** Simeon's oath before a Grand National Assembly with a constitutional settlement; an
election won by a constitutionalist coalition; a junta's return to the barracks under the Crown.

**Branch.** The Grand National Assembly of 1955; the Constitutional Court; the Civil Service Act; the
Royal Household Act (and the Fund); electoral reform; the Crown's reserve powers in a crisis.

**Foreign policy.** Neutral and Western-leaning: European institutions, the Council of Europe, a
Scandinavian-style neutrality; careful correctness with Moscow.

**Endings.** *The Crowned Republic* (a stable parliamentary monarchy in Europe's waiting room); *The
Hollow Crown* (the monarchy survives as decoration while corruption rules); *The Referendum* (the
monarchy votes itself out in a free vote).

## 3. Liberal Democracy — `BUR_liberal`

**Idea.** Rule of law, free press, markets, individual liberty, the West.

**Sub-ideologies:** `BUR_classical_liberalism`, `BUR_conservative_liberalism`,
`BUR_social_liberalism`, `BUR_liberal_republicanism`.

**Vehicle and leaders.** Democratic Party (Grancharov); Union for Rights and Equality (Halilov) as a
minority-rights partner; Mavrodieva as a possible minister of information.

**Popularity drivers.** Western Influence; prosperity and urban growth; press freedom laws; low Army
Loyalty to anyone but the constitution; scandals (THORN funding) hurt.

**Routes to power.** An election and a Democratic-led coalition; a post-junta transition; a
republican referendum.

**Branch.** Press Law; independent judiciary; market reform and foreign investment; the Western
credit package; civil rights and minority protection; a liberal republic or a liberal monarchy;
NATO or Austrian-style neutrality.

**Foreign policy.** Westward: Council of Europe, EEC association, US aid; the big gamble is NATO
membership, which ends neutrality and provokes Moscow; the safer choice is armed Western neutrality.

**Endings.** *The Open Door* (Bulgaria in the West, prosperous and dependent); *The Neutral Democracy*
(an Austrian-style success); *The Weimar Road* (democracy falls to a coup or to the street).

## 4. Social Democracy — `BUR_socdem`

**Idea.** Labour rights, a welfare state, a mixed economy, neutralism. The Broad Socialists' tradition,
modernised on the Swedish model.

**Sub-ideologies:** `BUR_reformist_socdem`, `BUR_democratic_socialism`, `BUR_trade_unionism`,
`BUR_neutralist_socialism`.

**Vehicle and leaders.** Social Democratic Party (Lulchev, then Lazarova); a "Labour–Peasant
Concord" with Pladne is its natural coalition.

**Popularity drivers.** Urban workforce growth; Public Unrest from strikes (helps if handled well);
social insurance and housing; competition with the ULF (zero-sum).

**Routes to power.** Election and a Social Democrat–Pladne coalition; a post-junta transition.

**Branch.** Social insurance; public housing; nationalisation of the Arsenal (or not); the tobacco
monopoly; the Labour Code; co-determination; the question of working with communists.

**Foreign policy.** Neutral, Socialist International, Non-Aligned observer, bridge-builder between
blocs; détente initiatives; Helsinki.

**Endings.** *The Balkan Sweden* (a neutral welfare state); *The Third Way Closes* (squeezed out by
both blocs and the street); *The People's Front* (absorbed by the communists).

## 5. Agrarianism — `BUR_agrarian`

**Idea.** The peasant as the nation: land to those who work it, cooperatives, village democracy,
Stamboliyski's legacy. Split since 1948 into a left and a right wing.

**Sub-ideologies:** `BUR_left_agrarianism` (Pladne: radical democracy, cooperative socialism, land
reform), `BUR_right_agrarianism` (Vrabcha: smallholder property, order, Church, cooperation with the
Crown), `BUR_cooperative_agrarianism` (the cooperative commonwealth, a bridge between wings),
`BUR_agrarian_populism` (the Orange Guard tradition: direct action, plebiscitary leadership).

**Vehicle and leaders.** BANU–Pladne (Petkov, G. M. Dimitrov, Kirova); BANU–Vrabcha (Gichev,
Muraviev).

**Mechanic: Agrarian Unity.** A path-specific meter (0–100). Low unity splits the vote; high unity
lets BANU govern alone. Reunification is a long chain; the player can also deliberately keep the wings
apart and govern with one of them.

**Popularity drivers.** Harvests; grain and tobacco purchase prices; land reform; rural unrest; the
cooperative banks; memory of 1923 (any army interference helps them).

**Routes to power.** Election (Pladne-led coalition with Social Democrats, or Vrabcha-led coalition
with the Crown); a reunified BANU majority; an Orange Guard rising (populist route).

**Branch.** Land reform; the Cooperative Act; the cooperative banks; rural electrification; the
Orange Guard question; the Green International; reunification; agrarian education.

**Foreign policy.** Neutral; peasant internationalism; Balkan cooperation; suspicion of both
industrial superpowers; food diplomacy.

**Endings.** *The Kingdom of Cooperatives* / *The Peasant Republic* (a prosperous agrarian democracy);
*The Orange Terror* (populist authoritarianism); *The Last Harvest* (modernisation leaves the
peasant party behind and it collapses).

## 6. Marxism-Leninism — `BUR_marxist`

**Idea.** Revolution, the vanguard party, the Soviet alliance.

**Sub-ideologies:** `BUR_stalinism` (orthodox), `BUR_thaw_leninism` (Khrushchevite reform),
`BUR_vanguardism` (party-centred, pragmatic), `BUR_anti_revisionism` (Maoist alignment after the
Sino-Soviet split).

**Vehicle and leaders.** The banned Communist Party: the Muscovites (Chervenkov, Georgiev) and the
Sofia underground (Zhivkov, Yugov); the United Labour Front (Grozdanov) as legal face.

**Popularity drivers.** Eastern Influence; Public Unrest; unemployment and strikes; repression
(backfires: raises popularity and unrest); the Plovdiv shootings anniversary; exposure of the Kazanlak
Plot forgery (big boost); exposure of Grozdanov (big loss).

**Routes to power.** Civil war with Soviet volunteers through Varna; a Popular Front government
followed by a gradual takeover of the Interior Ministry and the army (a Prague-1948 style route);
Soviet intervention after a Western turn.

**Branch.** The People's Republic; the People's Courts question (repeat Ruse or not); collectivisation
(forced or voluntary, with visible human cost); industrialisation; Warsaw Pact and Comecon accession;
Varna as a Soviet base; the Sino-Soviet choice.

**Foreign policy.** Soviet bloc. Possible deviations: Maoist (break with Moscow), or deeper
integration ("the Sixteenth Republic").

**Endings.** *The Loyal Satellite* (a Warsaw Pact member reaching 1976 in stagnation); *The Sixteenth
Republic* (Bulgaria asks to join the USSR, a dark ending); *The Spring Crushed* (a reform attempt ends
under Soviet tanks).

## 7. National Communism — `BUR_natcom`

**Idea.** Socialism without Moscow. Communists who fought in Bulgaria rather than waited in Moscow.

**Sub-ideologies:** `BUR_independent_socialism` (Yugoslav-style non-alignment),
`BUR_patriotic_socialism` (nationalist communism), `BUR_partisan_socialism` (the partisan veterans'
egalitarian militarism), `BUR_market_socialism` (reformist economics).

**Vehicle and leaders.** Home communists around Traicho Kostov (if released). Can split from a
Marxist-Leninist government (1956 is the classic moment) or win the communist movement before taking
power.

**Popularity drivers.** Eastern Influence low with leftist sentiment high; Soviet pressure (helps);
nationalist grievances; Kostov's release and reputation.

**Routes to power.** Communist victory in civil war with the home faction ahead; a split from the
Marxist-Leninist path after Hungary 1956; a coalition with left Agrarians (rare).

**Branch.** The break with Moscow; the Varna question (expel the lease early); self-management
experiments; a Yugoslav rapprochement (and the Pirin trade-off); the personality cult question.

**Foreign policy.** Non-aligned; Belgrade conference; balancing USSR and China; a socialist Balkan
federation with Yugoslavia is possible (overlaps with Federalism).

**Endings.** *The Bulgarian Road* (an independent socialist state); *The Partisan Tsardom* (an isolated
personality cult); *Brotherly Help* (Soviet intervention ends the experiment).

## 8. Libertarian Socialism — `BUR_libsoc`

**Idea.** Self-management without a state: communes, councils, cooperatives. Bulgaria had one of the
Balkans' strongest anarchist movements before 1945; its cooperatives survived the war.

**Sub-ideologies:** `BUR_anarcho_communism`, `BUR_anarcho_syndicalism`, `BUR_cooperative_socialism`,
`BUR_council_communism`.

**Vehicle and leaders.** The Free Cooperatives and the Anarchist Federation (Doseva, Kalchev);
possible allies among Pladne's Orange Guard youth and dissident home communists.

**Popularity drivers.** Cooperative membership; strikes handled by self-organisation; collapse of
central authority (civil war); disillusion with every party.

**Routes to power.** A civil war in which the state collapses and the Federation of Free Communes
holds Plovdiv, the Rhodopes and Pirin; later, a cooperative "second revolution" from a left Agrarian or
Social Democratic government in crisis. Hard, rare, real.

**Branch.** The Plovdiv Commune; the Council Federation's constitution; defending a stateless society
(militias, the caches); the cooperative economy; relations with the countryside; the bureaucracy
creeping back.

**Mechanic: Federation cohesion.** Communes can secede; the player governs by persuasion, congresses
and mandates, not orders.

**Foreign policy.** Hostile to both blocs; solidarity networks (Spanish exiles in France, Yugoslav
dissidents, Western New Left from the 1960s); international brigades of volunteers; survival by
deterrence (the mountains, the caches).

**Endings.** *The Free Federation* (an experimental society survives to 1976); *The Commune Falls*
(crushed from outside or by a coup); *The New Bureaucracy* (the councils become a state).

## 9. Christian Democracy — `BUR_chrdem`

**Idea.** Christian social teaching in an Orthodox country: family, Church autonomy, social market,
anti-communism with a human face, European integration through Italy and Germany.

**Sub-ideologies:** `BUR_orthodox_democracy`, `BUR_christian_social`, `BUR_conservative_chrdem`,
`BUR_ecumenical_democracy`.

**Vehicle and leaders.** Christian Democratic Union (Zahariev); the Exarch's patronage until 1957.

**Popularity drivers.** The Church's standing; threats to religion; family policy; Italian and German
support; the Exarch's succession (1957) can make or break it.

**Routes to power.** A coalition crisis resolved through the Exarch's mediation; an election after a
communist scare; leadership of a centre-right coalition.

**Branch.** The Concordat of Concord (Church and state); social market economy; family and education
law; the Exarchate's succession; Christian trade unions; European integration.

**Foreign policy.** Western Europe (Rome, Bonn), Vatican diplomacy, ecumenical bridges to Istanbul and
Moscow patriarchates.

**Endings.** *The Party of the Nation* (dominant-party democracy, stable and clientelist); *The
Crusade* (clerical authoritarian drift); *The Secular Turn* (it wins and the country secularises anyway).

## 10. Military Junta — `BUR_junta`

**Idea.** The army as guardian of the nation when politicians fail. The Military League's tradition
(1923, 1934).

**Sub-ideologies:** `BUR_caretaker_junta` (temporary, promises elections), `BUR_praetorianism` (the
army as permanent arbiter), `BUR_modernising_junta` (Zveno model, reforms from above),
`BUR_colonels_regime` (hardline, repressive).

**Vehicle and leaders.** The Military League (Yankulov); Danailov as reluctant strongman.

**Popularity drivers.** Army Loyalty (to the army, not to the state); Public Unrest; humiliations; fear
of communism; corruption scandals.

**Routes to power.** Coups (several variants with different leaders, allies and targets); a
civil war won by the army; a government inviting the army in.

**Branch.** The National Salvation Council; tearing up the 65,000 ceiling; the caches; purges or
reconciliation; the junta's own factions; the road back to the barracks or deeper in.

**Foreign policy.** Armed neutrality or a Western lean (the Greek colonels and Turkish generals as
peers); revisionism tempting; arms purchases from anyone.

**Endings.** *Return to the Barracks* (the junta hands over power); *The Barracks Republic* (coup
follows coup); *The Garrison State* (a militarised fortress survives).

## 11. National Conservatism — `BUR_natcon`

**Idea.** Nation, order, Church, property, the army, revision of the Armistice. A respectable right
that wants the lost lands back.

**Sub-ideologies:** `BUR_revisionism`, `BUR_paternal_conservatism`, `BUR_authoritarian_nationalism`,
`BUR_national_populism`.

**Vehicle and leaders.** National Union (Vazharov); refugee lobbies; IMRO's political friends.

**Popularity drivers.** National humiliations (Pirin, Dobruja, the Varna lease); refugee lobbies; the
Rila Veterans' Association; Armistice violations by others; low Coalition Stability.

**Routes to power.** Election on a nationalist wave; appointment by a royal or military government;
a junta handing over to civilians of the right.

**Branch.** Repudiating the Armistice (or renegotiating it); rearmament; the national education
programme; the Pirin campaign; managing IMRO; keeping the Legion out (or failing to).

**Foreign policy.** Revisionist; flexible alignment (whoever helps with the lost lands); risk of
isolation.

**Endings.** *Greater Bulgaria* (expansion achieved, at a cost that the epilogue counts); *Fortress
Bulgaria* (stable conservative state, borders unchanged); *The Pariah* (isolated, sanctioned,
radicalised).

## 12. Fascism — `BUR_fascist`

**Idea.** The Legion's national revolution: one leader, one nation, violence as politics. An
antagonist-leaning path.

**Writing rules:** never glorified. Its events show the costs: victims' perspectives, corruption,
economic decay, international isolation, the destruction of its own followers. No genocidal or
population-transfer mechanics exist. It is playable because history must be resisted to be understood,
and because the player who chooses it should feel what it is.

**Sub-ideologies:** `BUR_legionarism`, `BUR_ratnik_ultranationalism`, `BUR_corporatist_fascism`.

**Vehicle and leaders.** The Legion (Vulchev); can capture the National Union's youth wing.

**Popularity drivers.** Very high Public Unrest with humiliation; economic collapse; army split; failed
coups by others.

**Routes to power.** A Legion putsch during a collapse; the radicalisation of a National Conservative
government (Vazharov outflanked).

**Branch.** The New Order Decrees; the cult of the war dead; the purge; the war economy; the march on
the lost lands. Each step carries visible human and political cost.

**Foreign policy.** Isolated; sanctions from both blocs; possible great power intervention.

**Endings.** *The Iron Night* (collapse in war or coup); *The Pariah State* (isolation and slow
suffocation); *The Reckoning* (overthrown and tried). There is no good ending.

## 13. Technocracy — `BUR_technocrat`

**Idea.** Government by expertise: plans, engineers, statistics, electrification, the atom.

**Sub-ideologies:** `BUR_planning_technocracy`, `BUR_developmentalism`, `BUR_cybernetic_governance`,
`BUR_managerialism`.

**Vehicle and leaders.** Zveno Circle (Nedev); younger officers and economists.

**Popularity drivers.** Deadlock in the Assembly (hung parliaments, failed governments); economic
crisis; successful infrastructure projects; corruption scandals of the parties.

**Routes to power.** A "government of experts" after repeated deadlock; a modernising junta handing
over to technocrats; a constitutional monarchy appointing a non-party cabinet.

**Branch.** The National Plan; electrification and the Maritsa lignite complex; the Institute of
Cybernetics; Buhovo and nuclear power; computing and electronics; the legitimacy problem (who elected
the experts?).

**Foreign policy.** Pragmatic neutrality; technology from whoever sells it (Swedish, French, Soviet,
Japanese); nuclear diplomacy.

**Endings.** *The Engineered State* (prosperous, depoliticised, fragile); *The Atom Kingdom* (a nuclear
threshold state, never a tested device: Technocracy is not in the extreme set of D-017); *The Experts
Fall* (a populist backlash).

## 14. Federalism — `BUR_federalist`

**Idea.** The Balkans' tragedy is nationalism; the cure is federation. Rooted in Stamboliyski's Balkan
peasant federation, the federalist left of old IMRO, liberal European federalism and the 1934 Balkan
Entente.

**Sub-ideologies:** `BUR_socialist_federalism` (Socialist Balkan Federation),
`BUR_peasant_federalism` (the Green International), `BUR_liberal_confederalism` (customs union and
confederation, EEC-style), `BUR_autonomism` (regional autonomy, Pirin and Macedonia as bridges).
Elsewhere in the world: Pan-Arabism, Pan-Africanism and European federalism map here.

**Vehicle and leaders.** Balkan Union (Pandev); the Pirin Council (Shandanov) as an ally; federalist
wings of Pladne and the home communists.

**Popularity drivers.** Successful Balkan cooperation; the Pirin plebiscite turning into a federal
compromise; trade with neighbours; war-weariness; repression of minorities (hurts).

**Routes to power.** Rarely in the Regency Crisis (as a kingmaker); more often in Era II after a
Balkan crisis or a plebiscite compromise, or by conversion of a left Agrarian or National Communist
government.

**Branch.** The Balkan Customs Union; the Pirin compromise; federation treaties (with Yugoslavia,
Albania, Greece, Romania; each a long chain with referendums); federal institutions; nationalist
backlash at home and abroad. Expansion by union, not conquest.

**Foreign policy.** Non-aligned; regional integration; both great powers suspicious (each killed a
Balkan federation plan before).

**Endings.** *The Federation of the Balkans* (achieved, fragile); *The Paper Federation* (a customs
union and nothing more); *The Federal Fracture* (it breaks apart in nationalist crisis).

---

## Mapping the 1954 world onto the fourteen ideologies (Phase 1)

| Government type | Ideology | Examples |
|---|---|---|
| Absolute and ruling monarchies | Royal Authoritarianism | Saudi Arabia, Ethiopia, Yemen, Nepal, Afghanistan |
| Parliamentary monarchies | Constitutional Monarchism or the governing party's ideology | Greece (Papagos: National Conservatism), Britain (Conservative: Liberal Democracy, conservative-liberal sub-ideology), Sweden (Social Democracy) |
| Western liberal democracies | Liberal Democracy | USA, France (varies), Turkey (Democrat Party) |
| Social democratic governments | Social Democracy | Sweden, Norway, Denmark |
| Christian democratic governments | Christian Democracy | West Germany, Italy, Belgium |
| Soviet bloc | Marxism-Leninism | USSR, Romania, Albania, Hungary, Poland, Czechoslovakia, East Germany, China, North Korea, North Vietnam |
| Independent communists | National Communism | Yugoslavia |
| Military regimes and caudillos | Military Junta | Egypt (to 1956, then Federalism/Pan-Arabism for Nasser), Thailand, Paraguay, Dominican Republic, Nicaragua |
| Conservative dictatorships | National Conservatism | Spain, Portugal, South Africa (with critical writing), Taiwan (KMT) |
| Planning-heavy states | Technocracy | none at start |
| Free Territory of Pirin | Liberal Democracy (administrator), with strong Federalist and National Conservative currents | — |
