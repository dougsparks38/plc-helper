# Rung template: message state machine

All of these rungs go in one routine named `Comms_Messages`, whichever partners
it reads. Logic that fills our outgoing arrays goes in the data routines
(`Comms_AREA1_to_AREA2`), not here.

Example: AREA1 reads 32 DINTs and 128 REALs from AREA2, and 32 DINTs from AREA3.
Rungs are in L5X text form, with v36+ spelling (EQ, NE, GT, LT, MOVE). Use the
spelling the project's export uses.

## Rungs

**Rung 0: header**

Comment: "Message state machine. Runs one message at a time. A failed message is
flagged and skipped, so it does not hold up the others."

```
NOP();
```

**Rung 1: state log.** Newest state in [99], oldest in [0].

```
NE(MSG_State,MSG_StateLog[99])[CPS(MSG_StateLog[1],MSG_StateLog[0],99) ,MOVE(MSG_State,MSG_StateLog[99]) ];
```

**Rung 2: first scan**

```
XIC(S:FS)MOVE(0,MSG_State);
```

**Rung 3: allow one state change per scan**

```
OTU(MSG_StateChanged);
```

**Rung 4: state 0, delay**

Comment: "State 0: wait before the first message, to limit network traffic."

```
EQ(MSG_State,0)XIO(MSG_StateChanged)[TON(MSG_Wait,?,?) ,XIC(MSG_Wait.DN) MOVE(1,MSG_State) OTL(MSG_StateChanged) ];
```

**Rung 5: state 1**

Comment: "State 1: read 32 DINTs from AREA2."

```
EQ(MSG_State,1)XIO(MSG_StateChanged)[MSG(MSG01_AREA2_DINTs) ,TON(MSG01_Tmr,?,?) ,XIC(MSG01_AREA2_DINTs.DN) MOVE(2,MSG_State) OTL(MSG_StateChanged) OTU(MSG01_Problem) ,XIO(MSG_StateChanged) [XIC(MSG01_AREA2_DINTs.ER) ,XIC(MSG01_Tmr.DN) ] MOVE(2,MSG_State) OTL(MSG_StateChanged) OTL(MSG01_Problem) ];
```

**Rung 6: state 2**

Comment: "State 2: read 128 REALs from AREA2."

```
EQ(MSG_State,2)XIO(MSG_StateChanged)[MSG(MSG02_AREA2_REALs) ,TON(MSG02_Tmr,?,?) ,XIC(MSG02_AREA2_REALs.DN) MOVE(3,MSG_State) OTL(MSG_StateChanged) OTU(MSG02_Problem) ,XIO(MSG_StateChanged) [XIC(MSG02_AREA2_REALs.ER) ,XIC(MSG02_Tmr.DN) ] MOVE(3,MSG_State) OTL(MSG_StateChanged) OTL(MSG02_Problem) ];
```

**Rung 7: state 3, the last message, goes back to 0**

Comment: "State 3: read 32 DINTs from AREA3."

```
EQ(MSG_State,3)XIO(MSG_StateChanged)[MSG(MSG03_AREA3_DINTs) ,TON(MSG03_Tmr,?,?) ,XIC(MSG03_AREA3_DINTs.DN) MOVE(0,MSG_State) OTL(MSG_StateChanged) OTU(MSG03_Problem) ,XIO(MSG_StateChanged) [XIC(MSG03_AREA3_DINTs.ER) ,XIC(MSG03_Tmr.DN) ] MOVE(0,MSG_State) OTL(MSG_StateChanged) OTL(MSG03_Problem) ];
```

**Rung 8: catch-all.** The GT value is the last message's state number.

Comment: "If the state is not one used above, start over."

```
[LT(MSG_State,0) ,GT(MSG_State,3) ]MOVE(0,MSG_State)OTL(MSG_StateChanged);
```

**Rungs 9 and 10: communication lost with AREA2**

Comment on rung 9: "Communication lost with AREA2: any of its messages has been
failing for 1 minute."

```
[XIC(MSG01_Problem) ,XIC(MSG02_Problem) ]TON(Comms_AREA2_Lost_Tmr,?,?);
```

```
XIC(Comms_AREA2_Lost_Tmr.DN)OTE(Comms_AREA2_Lost_alm);
```

**Rungs 11 and 12: communication lost with AREA3**

Comment on rung 11: "Communication lost with AREA3: its message has been failing
for 1 minute."

```
XIC(MSG03_Problem)TON(Comms_AREA3_Lost_Tmr,?,?);
```

```
XIC(Comms_AREA3_Lost_Tmr.DN)OTE(Comms_AREA3_Lost_alm);
```

If the project uses an alarm AOI, use one instance per partner in place of the
TON and OTE, in the form the project's other alarms use. Read the AOI first. If
it has its own delay timer, set the 1 minute there and leave out the TON, or the
two delays add up. Its default delay is often only a few seconds.

## Why it is built this way

- **MSG is the first branch.** A MSG starts when its rung goes from false to
  true, and that is also when the old DN and ER bits clear. Checking them ahead
  of the MSG would read the result of the previous pass.
- **`MSG_StateChanged` ends the scan's state work.** The next state's rung stays
  false until the following scan, so each MSG and timer starts fresh.
- **The failed branch has its own `XIO(MSG_StateChanged)`.** If done and timeout
  arrive in the same scan, done wins and no false problem is latched.
- **State 0 is also needed between passes.** With only one message, it is what
  makes the rung go false so the MSG can start again.
- **Problem bits are latched.** They hold between passes, so the alarm timer
  keeps running until that message succeeds. The time from cable pulled to alarm
  is therefore the rest of the current pass, plus the message timeout, plus the
  alarm delay.
- **The catch-all** recovers from a state number nothing handles, for example
  after a message was removed.

## Tags

| Tag | Type | Value |
|---|---|---|
| `MSG_State` | DINT | 0 |
| `MSG_StateChanged` | BOOL | 0 |
| `MSG_StateLog` | DINT[100] | 0 |
| `MSG_Wait` | TIMER | PRE 2000 |
| `MSG<nn>_<Source>_<type>` | MESSAGE, controller scope | per setup sheet |
| `MSG<nn>_Tmr` | TIMER | PRE 35000 |
| `MSG<nn>_Problem` | BOOL | 0 |
| `Comms_<Source>_to_<Destination>_DINTs` / `_REALs` | DINT or REAL array, controller scope | 0 |
| `Comms_<Partner>_Lost_Tmr` | TIMER | PRE 60000 |
| `Comms_<Partner>_Lost_alm` | BOOL | 0 |

Describe each array by its direction ("AREA2 - to - AREA1 DINTs"), and each used
element and bit by its meaning, with units or "(1 = ...)".
