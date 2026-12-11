## REMOVED Requirements

### Requirement: A trial is a grant with an allowance per feature
**Reason**: The Pro trial is removed (change open-features-drop-trial, #823): every feature but `unbranded` and `pro_help` is on the free plan, and the free-plan response limit from 12 January 2027 is the paywall.
**Migration**: None for creators. Existing grants give nothing new; a survey whose badge was switched off under a live grant keeps it off until the grant expires (plan-entitlements). The grant tables are dropped in a follow-up release.

### Requirement: Limits are declared in the feature registry
**Reason**: There are no trial limits; `TRIAL_ALLOWANCES` and `TRIAL_DAYS` are deleted.
**Migration**: None.

### Requirement: Claiming is an owner's explicit action
**Reason**: There is nothing to claim; the claim endpoint and the "Try Pro" control are deleted.
**Migration**: None.

### Requirement: `may` answers whether a feature can be used now
**Reason**: Without a trial the plan is the only answer; gates ask `Entitlements.has`.
**Migration**: Call sites of `billing.trial.may` and `Entitlements.may` use `has`.

### Requirement: Consumption is one atomic statement per use
**Reason**: Nothing is counted any more.
**Migration**: Call sites of `billing.trial.use` / `consume` drop the call.

### Requirement: Each feature consumes at its point of use
**Reason**: Nothing is counted any more.
**Migration**: None.

### Requirement: A paid plan takes precedence and a lapse resumes the trial
**Reason**: There is no trial to resume.
**Migration**: None.

### Requirement: Plan & billing shows the trial
**Reason**: The trial band is deleted.
**Migration**: None.

### Requirement: The dashboard hero announces the trial to those who can start it
**Reason**: The `trial_available` audience predicate is deleted with the trial.
**Migration**: None.

### Requirement: Refusals name the trial state
**Reason**: Refusals no longer mention a trial; the API `pro_required` envelope loses its `trial` member.
**Migration**: None.

### Requirement: The trial starts itself on the first uncovered use
**Reason**: There is no trial to start.
**Migration**: None.

### Requirement: The trial announces its start and its end
**Reason**: The "trial started" and "trial ending" mails, their task and the `notify_trials_ending` run are deleted.
**Migration**: None.
