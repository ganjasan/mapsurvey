## Decisions

**Project is a relationship, not a plan code.** It is sold after a conversation, and the workspace
gets Pro by hand: a comped `Subscription` row, as the academic programme does. A third plan in
`billing/features.py` would buy nothing today: every gate asks `has`, and the only extra the
Project brings is people. So `pro_help` is deleted from the registry rather than moved, and the
enquiry form opens to everyone. A Free workspace is exactly who should ask for a Project.

**One project = one workspace.** We build the proposal and run the engagement in a workspace made
for the client's project, and at the end the workspace with its data is handed to the client. The
handoff is done by hand (ownership transfer) until #797.

**The price figure stays in one template.** "from $1,500" sits next to the Pro figures in
`partials/_plan_cards.html`, so every price on the site is one edit. `/services/` and the FAQ say
"priced per project" and link to the cards.

**Dateless copy, dated rule.** The cards, `/pricing/`, the landings and the help pages describe
Free as it will be: 50 responses of each survey to see and export. The limit's enforcement date
and the announcement (modal, strip, `free-plan-limit` help page, Terms) are untouched: the letters
promised full export until 12 January.

**Featured card.** On public pages the featured card is Project, because the primary ICP is the
consultancy. On Plan & billing it is Pro, the one thing that page can buy.

## Risks

- Until 12 January the free plan shows every response while the cards say 50. The owner accepted
  this. The announcement explains the date to existing users.
- Removing `pro_help` from the registry drops its label from the Pro card. Two paying Pro
  workspaces keep the help they were promised by mail; nothing in the product refused them help
  before, and the enquiry form stays open to them.
