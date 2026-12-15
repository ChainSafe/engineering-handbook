---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

can you review this daml PR before i merge? escrow v1.0.0 is already live on our canton testnet and mainnet.

PR description: "Adds a currency to Escrow so we can support non-USD deals; removes the unused Refund choice. Threat model: the agent is semi-trusted and can release funds; the asset is the escrowed amount; buyer and seller do not trust each other."

```diff
--- a/daml.yaml
+++ b/daml.yaml
@@
 sdk-version: 3.3.0
 name: escrow
-version: 1.0.0
+version: 1.1.0
 source: daml
 dependencies:
   - daml-prim
   - daml-stdlib

--- a/daml/Escrow.daml
+++ b/daml/Escrow.daml
@@
 template Escrow
   with
     buyer : Party
     seller : Party
     agent : Party
     amount : Decimal
+    currency : Text
   where
     signatory buyer, seller
     observer agent
     ensure amount > 0.0

-    choice Refund : ContractId Payout
-      controller agent
-      do create Payout with payer = seller; payee = buyer; amount
-
     choice Release : ContractId Payout
       controller agent
       do create Payout with payer = buyer; payee = seller; amount
```
