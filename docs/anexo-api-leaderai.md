# Anexo: catálogo de la API de LeaderAI

847 operaciones en 41 grupos: 841 extraídas del JavaScript público con un analizador sintáctico y 6 vistas solo en vivo. 43 filas tienen observación en vivo (✓).

- Todas las rutas cuelgan de `/api/v1`.
- `{id}` es una parte variable de la ruta que no se puede resolver de forma estática.
- Los campos del cuerpo son solo los escritos de forma literal en la llamada; `…` indica que hay más.
- `?` o `VAR` en el método: se decide en tiempo de ejecución.
- Faltan las llamadas cuya ruta se arma de forma dinámica y los webhooks entrantes, que solo ve el servidor.
- Que una operación exista en el código no significa que tu rol pueda usarla.

## Índice

| Grupo | Operaciones |
|---|---|
| `/admin` | 76 |
| `/agency` | 1 |
| `/agents` | 38 |
| `/assistant` | 12 |
| `/auth` | 36 |
| `/brand` | 197 |
| `/client` | 6 |
| `/devices` | 2 |
| `/m/idx-academia-hernandez` | 3 |
| `/m/idx-ai` | 31 |
| `/m/idx-booking` | 50 |
| `/m/idx-bsale` | 6 |
| `/m/idx-channel-meta` | 23 |
| `/m/idx-channel-telegram` | 2 |
| `/m/idx-channel-webhook` | 3 |
| `/m/idx-channels` | 25 |
| `/m/idx-crm` | 122 |
| `/m/idx-developer` | 29 |
| `/m/idx-ecommerce` | 25 |
| `/m/idx-enigma-apis` | 1 |
| `/m/idx-external-inbox` | 8 |
| `/m/idx-google-workspace` | 17 |
| `/m/idx-highlevel` | 20 |
| `/m/idx-mercadolibre` | 1 |
| `/m/idx-profitability` | 12 |
| `/m/idx-shopify` | 6 |
| `/m/idx-simplifies-admin` | 4 |
| `/m/idx-simplifies-booking` | 11 |
| `/m/idx-simplifies-store` | 7 |
| `/m/idx-tiendanube` | 8 |
| `/m/{id}` | 1 |
| `/mail` | 2 |
| `/notifications` | 2 |
| `/operator` | 12 |
| `/partners` | 17 |
| `/push` | 3 |
| `/store-app` | 1 |
| `/tenant` | 4 |
| `/upload` | 1 |
| `/workflow-runs` | 2 |
| `/workflows` | 20 |

## `/admin`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/admin/ai-credentials` |  |  |
| GET | `/admin/ai-usage/brands/{id}` |  |  |
| GET | `/admin/ai-usage/clients/{id}` |  |  |
| GET | `/admin/ai-usage/conversations/{id}` |  |  |
| GET | `/admin/ai-usage/summary` |  |  |
| GET | `/admin/audit-log` |  |  |
| GET | `/admin/audit-log/categories` |  |  |
| POST | `/admin/audit-log/stream-ticket` |  |  |
| GET | `/admin/brands` |  |  |
| POST | `/admin/brands` |  |  |
| POST | `/admin/brands/impersonate/{id}` |  |  |
| DELETE | `/admin/brands/{id}` |  |  |
| GET | `/admin/brands/{id}` |  |  |
| PUT | `/admin/brands/{id}` |  |  |
| POST | `/admin/brands/{id}/mark-agency` |  |  |
| PUT | `/admin/brands/{id}/meta-app` | partnerDisplayName |  |
| GET | `/admin/brands/{id}/modules` |  |  |
| GET | `/admin/brands/{id}/sections` |  |  |
| PATCH | `/admin/brands/{id}/sections` |  |  |
| POST | `/admin/brands/{id}/unmark-agency` |  |  |
| GET | `/admin/clients` |  |  |
| GET | `/admin/clients/health` |  |  |
| DELETE | `/admin/clients/{id}` |  |  |
| PUT | `/admin/clients/{id}` | name |  |
| GET | `/admin/clients/{id}/domain-paths` |  |  |
| POST | `/admin/clients/{id}/domain-paths` |  |  |
| DELETE | `/admin/clients/{id}/domain-paths/{id}` |  |  |
| GET | `/admin/clients/{id}/modules` |  |  |
| PUT | `/admin/clients/{id}/modules/{id}` | active |  |
| GET | `/admin/clients/{id}/overview` |  |  |
| GET | `/admin/clients/{id}/partner-link` |  |  |
| POST | `/admin/clients/{id}/reactivate` |  |  |
| POST | `/admin/clients/{id}/suspend` |  |  |
| GET | `/admin/domains` |  |  |
| POST | `/admin/domains` |  |  |
| DELETE | `/admin/domains/{id}` |  |  |
| GET | `/admin/domains/{id}` |  |  |
| POST | `/admin/domains/{id}/configure-nginx` |  |  |
| POST | `/admin/domains/{id}/probe` |  |  |
| POST | `/admin/domains/{id}/remove-nginx` |  |  |
| POST | `/admin/domains/{id}/ssl` |  |  |
| POST | `/admin/domains/{id}/verify-dns` |  |  |
| GET | `/admin/logs` |  |  |
| GET | `/admin/modules/matrix` |  |  |
| GET | `/admin/modules/{id}/brands/{id}/impact` |  |  |
| POST | `/admin/modules/{id}/brands/{id}/{id}` |  |  |
| POST | `/admin/partner-links/{id}/status` |  |  |
| POST | `/admin/partner-links/{id}/sync` |  |  |
| GET | `/admin/pulse` |  |  |
| GET | `/admin/pulse/series` |  |  |
| GET | `/admin/queues` |  |  |
| GET | `/admin/retry-events` |  |  |
| GET | `/admin/retry-events/groups` |  |  |
| POST | `/admin/retry-events/groups/{id}/cancel` |  |  |
| POST | `/admin/retry-events/{id}/cancel` |  |  |
| POST | `/admin/retry-events/{id}/run-now` |  |  |
| GET | `/admin/security/access` |  |  |
| GET | `/admin/security/bans` |  |  |
| POST | `/admin/security/bans` |  |  |
| DELETE | `/admin/security/bans/{id}` |  |  |
| GET | `/admin/security/cloudflare` |  |  |
| POST | `/admin/security/lockouts/clear` |  |  |
| GET | `/admin/security/whitelist` |  |  |
| POST | `/admin/security/whitelist` |  |  |
| DELETE | `/admin/security/whitelist/{id}` |  |  |
| GET | `/admin/services` |  |  |
| GET | `/admin/stacks` |  |  |
| GET | `/admin/stats/overview/system` |  |  |
| GET | `/admin/test-data` |  |  |
| DELETE | `/admin/test-data/channels/{id}` |  |  |
| GET | `/admin/users` |  |  |
| POST | `/admin/users` |  |  |
| DELETE | `/admin/users/{id}` |  |  |
| GET | `/admin/users/{id}` |  |  |
| PUT | `/admin/users/{id}` |  |  |
| GET | `/admin/weekly-reading` |  |  |

## `/agency`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/agency/audit-log` |  |  |

## `/agents`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/agents` |  |  |
| POST | `/agents` |  |  |
| POST | `/agents/provision` |  |  |
| DELETE | `/agents/{id}` |  |  |
| GET | `/agents/{id}` |  |  |
| PUT | `/agents/{id}` |  |  |
| GET | `/agents/{id}/artifacts` |  |  |
| GET | `/agents/{id}/artifacts/{id}` |  |  |
| GET | `/agents/{id}/budget` |  |  |
| PUT | `/agents/{id}/budget` |  |  |
| GET | `/agents/{id}/dreams` |  |  |
| PUT | `/agents/{id}/dreams/config` | enabled |  |
| GET | `/agents/{id}/files/by-path/{id}` |  |  |
| PUT | `/agents/{id}/files/by-path/{id}` | content, kind |  |
| POST | `/agents/{id}/files/by-path/{id}/append` | content |  |
| PUT | `/agents/{id}/heartbeat` |  |  |
| GET | `/agents/{id}/identity` |  |  |
| PATCH | `/agents/{id}/identity` |  |  |
| GET | `/agents/{id}/memory/daily` |  |  |
| GET | `/agents/{id}/memory/daily/{id}` |  |  |
| GET | `/agents/{id}/memory/search` |  |  |
| GET | `/agents/{id}/owner-peers` |  |  |
| POST | `/agents/{id}/owner-peers` |  |  |
| DELETE | `/agents/{id}/owner-peers/{id}` |  |  |
| PATCH | `/agents/{id}/owner-peers/{id}` | isPrimary |  |
| GET | `/agents/{id}/runs/latest/prompt` |  |  |
| GET | `/agents/{id}/schedules` |  |  |
| POST | `/agents/{id}/schedules` |  |  |
| DELETE | `/agents/{id}/schedules/{id}` |  |  |
| PUT | `/agents/{id}/schedules/{id}` |  |  |
| GET | `/agents/{id}/sessions` |  |  |
| GET | `/agents/{id}/sessions/{id}` |  |  |
| POST | `/agents/{id}/sessions/{id}/archive` |  |  |
| DELETE | `/agents/{id}/sessions/{id}/memory/{id}` |  |  |
| POST | `/agents/{id}/sessions/{id}/reset-memory` |  |  |
| POST | `/agents/{id}/trigger` |  |  |
| GET | `/agents/{id}/usage` |  |  |
| GET | `/agents/{id}/versions` |  |  |

## `/assistant`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/assistant/availability` |  | ✓ |
| ? | `/assistant/files` |  |  |
| DELETE | `/assistant/memory` |  |  |
| GET | `/assistant/memory` |  |  |
| POST | `/assistant/memory/restore` |  |  |
| DELETE | `/assistant/memory/{id}` |  |  |
| PATCH | `/assistant/memory/{id}` |  |  |
| POST | `/assistant/voice/live` | sessionId, sdp |  |
| POST | `/assistant/voice/live/{id}/close` |  |  |
| ? | `/assistant/voice/notes` |  |  |
| POST | `/assistant/voice/speech` |  |  |
| GET | `/assistant/voice/status` |  |  |

## `/auth`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/auth/account/deletion` |  |  |
| POST | `/auth/account/deletion` |  |  |
| POST | `/auth/agent-login` |  |  |
| POST | `/auth/apple` | challengeId, idToken, authorizationCode |  |
| POST | `/auth/apple/challenge` |  |  |
| POST | `/auth/apple/create` | ticket, …, marketingOptIn |  |
| POST | `/auth/apple/link` | ticket |  |
| POST | `/auth/client` | clientId |  |
| POST | `/auth/code/request` | email |  |
| POST | `/auth/code/verify` | email, code, …, marketingOptIn |  |
| POST | `/auth/forgot` | email |  |
| POST | `/auth/google/signin` | code, …, idToken |  |
| GET | `/auth/handoff/{id}` |  |  |
| POST | `/auth/impersonation/exchange` | code |  |
| POST | `/auth/login` | email, password |  |
| POST | `/auth/logout` |  |  |
| GET | `/auth/me` |  | ✓ |
| PATCH | `/auth/me` | name, navOrder |  |
| VAR | `/auth/onboarding` |  |  |
| GET | `/auth/onboarding/interview/question-voice/{id}` |  |  |
| POST | `/auth/onboarding/voice/transcribe` |  |  |
| GET | `/auth/onboarding{id}/sources/{id}/file` |  |  |
| PUT | `/auth/password` | currentPassword, newPassword |  |
| GET | `/auth/reset/{id}` |  |  |
| POST | `/auth/reset/{id}` | password |  |
| GET | `/auth/security` |  |  |
| DELETE | `/auth/security/passkeys/{id}` | stepUpToken |  |
| PATCH | `/auth/security/passkeys/{id}` | name |  |
| DELETE | `/auth/security/totp` | stepUpToken |  |
| DELETE | `/auth/sessions` |  |  |
| GET | `/auth/sessions` |  |  |
| DELETE | `/auth/sessions/{id}` |  |  |
| POST | `/auth/signup` | name, email, password, marketingOptIn, … |  |
| POST | `/auth/verify` | email |  |
| GET | `/auth/verify/{id}` |  |  |
| POST | `/auth/verify/{id}/confirm` |  |  |

## `/brand`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/brand/access-roles` |  |  |
| POST | `/brand/access-roles` |  |  |
| DELETE | `/brand/access-roles/{id}` |  |  |
| PUT | `/brand/access-roles/{id}` |  |  |
| GET | `/brand/agents` |  |  |
| GET | `/brand/ai-credential` |  |  |
| PUT | `/brand/ai-credential/configuration` |  |  |
| POST | `/brand/ai-credential/credentials` |  |  |
| DELETE | `/brand/ai-credential/credentials/{id}` |  |  |
| PATCH | `/brand/ai-credential/credentials/{id}` |  |  |
| PUT | `/brand/ai-credential/credentials/{id}/credit` |  |  |
| POST | `/brand/ai-credential/credentials/{id}/refresh` |  |  |
| PUT | `/brand/ai-credential/media` |  |  |
| PUT | `/brand/ai-credential/order` | credentialIds |  |
| POST | `/brand/ai-credential/{id}/login` |  |  |
| GET | `/brand/ai-credential/{id}/login/{id}` |  |  |
| GET | `/brand/ai-dashboard/config` |  |  |
| PUT | `/brand/ai-dashboard/config` |  |  |
| POST | `/brand/ai-dashboard/run` |  |  |
| GET | `/brand/ai-usage/clients/{id}` |  |  |
| GET | `/brand/ai-usage/clients/{id}/conversations` |  |  |
| GET | `/brand/ai-usage/summary` |  |  |
| GET | `/brand/audit-log` |  |  |
| GET | `/brand/audit-log/categories` |  |  |
| GET | `/brand/clients` |  |  |
| POST | `/brand/clients` | name, … |  |
| DELETE | `/brand/clients/{id}` |  |  |
| GET | `/brand/clients/{id}` |  | ✓ |
| PATCH | `/brand/clients/{id}` |  |  |
| PUT | `/brand/clients/{id}` | multiBranchEnabled, name, status, channelLimit, conversationOpeningDripMinutes |  |
| GET | `/brand/clients/{id}/activity` |  |  |
| GET | `/brand/clients/{id}/agent-test` |  | ✓ |
| GET | `/brand/clients/{id}/agent-test/stream` |  | ✓ |
| GET | `/brand/clients/{id}/assistant` |  |  |
| PUT | `/brand/clients/{id}/assistant` | enabled |  |
| GET | `/brand/clients/{id}/branches` |  |  |
| POST | `/brand/clients/{id}/branches` | name, slug, status, settings |  |
| DELETE | `/brand/clients/{id}/branches/{id}` |  |  |
| PUT | `/brand/clients/{id}/branches/{id}` | status, settings |  |
| PUT | `/brand/clients/{id}/branches/{id}/storefront` | storefrontType, domainId, enabled |  |
| GET | `/brand/clients/{id}/branding` |  |  |
| PUT | `/brand/clients/{id}/branding` |  |  |
| POST | `/brand/clients/{id}/domains/paths` |  |  |
| DELETE | `/brand/clients/{id}/domains/paths/{id}` |  |  |
| PUT | `/brand/clients/{id}/domains/paths/{id}` |  |  |
| GET | `/brand/clients/{id}/handoff-notifications` |  |  |
| PUT | `/brand/clients/{id}/handoff-notifications` |  |  |
| POST | `/brand/clients/{id}/handoff-notifications/test` | … |  |
| GET | `/brand/clients/{id}/modules` |  | ✓ |
| PUT | `/brand/clients/{id}/modules` | moduleId, active |  |
| GET | `/brand/clients/{id}/onboarding-ai/question-voice/{id}` |  |  |
| POST | `/brand/clients/{id}/onboarding-ai/reopen-review` |  |  |
| POST | `/brand/clients/{id}/onboarding-ai/review-draft` |  |  |
| POST | `/brand/clients/{id}/onboarding-ai/start` |  |  |
| GET | `/brand/clients/{id}/onboarding-ai/state` |  | ✓ |
| POST | `/brand/clients/{id}/onboarding-ai/turn` |  |  |
| PUT | `/brand/clients/{id}/onboarding/business` | …, needs |  |
| GET | `/brand/clients/{id}/onboarding/business/places/{id}` |  |  |
| GET | `/brand/clients/{id}/onboarding/business/search` |  |  |
| POST | `/brand/clients/{id}/onboarding/launch` |  |  |
| GET | `/brand/clients/{id}/onboarding/preparation` |  |  |
| POST | `/brand/clients/{id}/onboarding/prepare` | wait, … |  |
| GET | `/brand/clients/{id}/onboarding/profile` |  | ✓ |
| POST | `/brand/clients/{id}/onboarding/profile` |  |  |
| GET | `/brand/clients/{id}/onboarding/specialties` |  |  |
| GET | `/brand/clients/{id}/onboarding/survey` |  |  |
| POST | `/brand/clients/{id}/reactivate` |  |  |
| GET | `/brand/clients/{id}/settings` |  | ✓ |
| PUT | `/brand/clients/{id}/settings` |  |  |
| GET | `/brand/clients/{id}/setup/status` |  | ✓ |
| POST | `/brand/clients/{id}/snapshots` | name |  |
| POST | `/brand/clients/{id}/snapshots/{id}/apply` |  |  |
| PUT | `/brand/clients/{id}/storefront` |  |  |
| GET | `/brand/clients/{id}/subscription` |  | ✓ |
| POST | `/brand/clients/{id}/subscription/cancel` |  |  |
| POST | `/brand/clients/{id}/subscription/change-plan` |  |  |
| POST | `/brand/clients/{id}/subscription/checkout` |  |  |
| POST | `/brand/clients/{id}/suspend` |  |  |
| GET | `/brand/clients/{id}/usage` |  |  |
| GET | `/brand/content-reports` |  |  |
| PATCH | `/brand/content-reports/{id}` | resolution |  |
| GET | `/brand/dashboard/acquisition` |  | ✓ |
| GET | `/brand/dashboard/acquisition/evidence` |  |  |
| POST | `/brand/dashboard/chat` | content, … |  |
| GET | `/brand/dashboard/commercial` |  | ✓ |
| GET | `/brand/dashboard/definitions` |  |  |
| PUT | `/brand/dashboard/definitions` | clientId, … |  |
| DELETE | `/brand/dashboard/meta-ads` |  |  |
| PUT | `/brand/dashboard/meta-ads/account` | clientId, accountId |  |
| POST | `/brand/dashboard/meta-ads/connect` | clientId, returnUrl |  |
| PUT | `/brand/dashboard/meta-ads/dataset` | clientId, accountId, datasetId |  |
| GET | `/brand/dashboard/meta-ads/datasets` |  |  |
| GET | `/brand/dashboard/meta-ads/report` |  |  |
| GET | `/brand/dashboard/overview` |  | ✓ |
| GET | `/brand/dashboard/series` |  | ✓ |
| GET | `/brand/dashboard/tasks` |  | ✓ |
| PATCH | `/brand/dashboard/tasks/{id}` | status, … |  |
| GET | `/brand/dashboard/weekly` |  |  |
| GET | `/brand/domain-paths` |  |  |
| GET | `/brand/domains` |  |  |
| PATCH | `/brand/finance/ai-credentials/{id}` | monthlyFeeUsd |  |
| POST | `/brand/finance/charges/{id}/attended` |  |  |
| POST | `/brand/finance/charges/{id}/promise` | promisedFor |  |
| POST | `/brand/finance/charges/{id}/waive` | reason |  |
| GET | `/brand/finance/clients/{id}` |  |  |
| POST | `/brand/finance/clients/{id}/payments` |  |  |
| PUT | `/brand/finance/clients/{id}/profile` |  |  |
| POST | `/brand/finance/collections/refresh` |  |  |
| GET | `/brand/finance/costs` |  |  |
| POST | `/brand/finance/costs` |  |  |
| DELETE | `/brand/finance/costs/{id}` |  |  |
| PATCH | `/brand/finance/costs/{id}` |  |  |
| GET | `/brand/finance/messages` |  |  |
| PATCH | `/brand/finance/messages/{id}` | body |  |
| POST | `/brand/finance/messages/{id}/send` |  |  |
| POST | `/brand/finance/messages/{id}/skip` |  |  |
| GET | `/brand/finance/overview` |  |  |
| GET | `/brand/finance/payments` |  |  |
| POST | `/brand/finance/payments/{id}/confirm` |  |  |
| POST | `/brand/finance/payments/{id}/reject` |  |  |
| GET | `/brand/finance/settings` |  |  |
| PATCH | `/brand/finance/settings` |  |  |
| VAR | `/brand/mail` |  |  |
| GET | `/brand/media-credentials` |  |  |
| POST | `/brand/media-credentials/codex/login` |  |  |
| GET | `/brand/media-credentials/codex/login/{id}` |  |  |
| DELETE | `/brand/media-credentials/credentials/{id}` |  |  |
| PATCH | `/brand/media-credentials/credentials/{id}` |  |  |
| POST | `/brand/media-credentials/credentials/{id}/refresh` |  |  |
| POST | `/brand/media-credentials/{id}/credentials` |  |  |
| PUT | `/brand/media-credentials/{id}/order` | credentialIds |  |
| GET | `/brand/modules/overview` |  |  |
| PATCH | `/brand/modules/{id}` |  |  |
| GET | `/brand/modules/{id}/clients` |  |  |
| GET | `/brand/onboarding-ai/config` |  |  |
| PUT | `/brand/onboarding-ai/config` |  |  |
| GET | `/brand/onboarding/business/places/{id}` |  |  |
| GET | `/brand/onboarding/business/search` |  |  |
| GET | `/brand/onboarding/runs` |  |  |
| POST | `/brand/onboarding/runs` | businessName, clientId |  |
| GET | `/brand/onboarding/runs/{id}` |  |  |
| PATCH | `/brand/onboarding/runs/{id}` |  |  |
| POST | `/brand/onboarding/runs/{id}/abandon` |  |  |
| PUT | `/brand/onboarding/runs/{id}/business` |  |  |
| POST | `/brand/onboarding/runs/{id}/business/suggestion` |  |  |
| POST | `/brand/onboarding/runs/{id}/handoff` |  |  |
| POST | `/brand/onboarding/runs/{id}/park` |  |  |
| POST | `/brand/onboarding/runs/{id}/resume` |  |  |
| GET | `/brand/onboarding/specialties` |  |  |
| GET | `/brand/overview/clients` |  |  |
| PATCH | `/brand/overview/clients/{id}` | hidden |  |
| GET | `/brand/product-usage` |  |  |
| POST | `/brand/product-usage/views` | feature, viewport |  |
| GET | `/brand/settings/account` |  |  |
| PATCH | `/brand/settings/account` |  |  |
| GET | `/brand/settings/help` |  |  |
| PUT | `/brand/settings/help` | enabled, name, supportClientId, domainId |  |
| GET | `/brand/settings/limits` |  |  |
| PUT | `/brand/settings/limits` | … |  |
| GET | `/brand/settings/modules` |  |  |
| GET | `/brand/settings/onboarding-templates` |  |  |
| PUT | `/brand/settings/onboarding-templates` |  |  |
| POST | `/brand/settings/onboarding-templates/library` |  |  |
| GET | `/brand/settings/voice` |  |  |
| PUT | `/brand/settings/voice` |  |  |
| GET | `/brand/snapshots` |  |  |
| DELETE | `/brand/snapshots/{id}` |  |  |
| GET | `/brand/statistics/clients` |  |  |
| GET | `/brand/statistics/summary` |  |  |
| GET | `/brand/statistics/timeseries` |  |  |
| GET | `/brand/subscriptions` |  |  |
| GET | `/brand/supervisor/config` |  |  |
| PUT | `/brand/supervisor/config` |  |  |
| POST | `/brand/supervisor/run` |  |  |
| GET | `/brand/support/businesses` |  |  |
| GET | `/brand/support/clients/{id}` |  |  |
| POST | `/brand/support/clients/{id}/insight` |  |  |
| GET | `/brand/support/clients/{id}/insight/{id}` |  |  |
| GET | `/brand/support/groups` |  |  |
| POST | `/brand/support/groups/{id}/confirm` | clientId |  |
| POST | `/brand/support/groups/{id}/ignore` |  |  |
| GET | `/brand/support/line` |  |  |
| POST | `/brand/support/line/connect` |  |  |
| GET | `/brand/support/settings` |  |  |
| PUT | `/brand/support/settings` |  |  |
| GET | `/brand/support/tickets` |  |  |
| POST | `/brand/support/tickets` |  |  |
| GET | `/brand/support/tickets/{id}` |  |  |
| PATCH | `/brand/support/tickets/{id}` |  |  |
| POST | `/brand/support/tickets/{id}/notes` | text |  |
| POST | `/brand/support/tickets/{id}/reply` | text |  |
| GET | `/brand/users` |  |  |
| POST | `/brand/users` |  |  |
| DELETE | `/brand/users/{id}` |  |  |
| PUT | `/brand/users/{id}` |  |  |
| POST | `/brand/users/{id}/invitation` |  |  |
| GET | `/brand/workflows` |  |  |

## `/client`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/client/ai/availability` |  | ✓ |
| PATCH | `/client/ai/availability` | paused |  |
| GET | `/client/business-profile` |  |  |
| GET | `/client/contact-lists` |  | ✓ |
| POST | `/client/meta-pixel/check` |  |  |
| GET | `/client/nav-order` |  | ✓ |

## `/devices`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| POST | `/devices` | installationId, platform, token, … |  |
| DELETE | `/devices/{id}` |  |  |

## `/m/idx-academia-hernandez`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-academia-hernandez/admin/config` |  |  |
| PUT | `/m/idx-academia-hernandez/admin/config` |  |  |
| POST | `/m/idx-academia-hernandez/admin/config/test` |  |  |

## `/m/idx-ai`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-ai/assistants` |  |  |
| GET | `/m/idx-ai/brand/assistants` |  |  |
| GET | `/m/idx-ai/brand/channels` |  |  |
| GET | `/m/idx-ai/campaigns` |  |  |
| POST | `/m/idx-ai/campaigns` | …, status |  |
| GET | `/m/idx-ai/campaigns/audience/facets` |  |  |
| GET | `/m/idx-ai/campaigns/audience/preview` |  |  |
| GET | `/m/idx-ai/campaigns/channels` |  |  |
| DELETE | `/m/idx-ai/campaigns/opt-outs/{id}` |  |  |
| GET | `/m/idx-ai/campaigns/opt-outs/{id}` |  |  |
| POST | `/m/idx-ai/campaigns/opt-outs/{id}` |  |  |
| POST | `/m/idx-ai/campaigns/resolve-audience` |  |  |
| GET | `/m/idx-ai/campaigns/settings` |  |  |
| PUT | `/m/idx-ai/campaigns/settings` | liteDailyCap |  |
| GET | `/m/idx-ai/campaigns/templates` |  |  |
| DELETE | `/m/idx-ai/campaigns/{id}` |  |  |
| GET | `/m/idx-ai/campaigns/{id}` |  |  |
| PATCH | `/m/idx-ai/campaigns/{id}` |  |  |
| POST | `/m/idx-ai/campaigns/{id}/launch` |  |  |
| GET | `/m/idx-ai/campaigns/{id}/recipients` |  |  |
| PUT | `/m/idx-ai/campaigns/{id}/status` | status |  |
| GET | `/m/idx-ai/channels` |  | ✓ |
| POST | `/m/idx-ai/channels` | type, …, config |  |
| DELETE | `/m/idx-ai/channels/{id}` |  |  |
| PUT | `/m/idx-ai/channels/{id}` | config |  |
| GET | `/m/idx-ai/channels/{id}/ai-mode` |  |  |
| GET | `/m/idx-ai/chat/profile` |  | ✓ |
| GET | `/m/idx-ai/voices` |  |  |
| POST | `/m/idx-ai/voices` |  |  |
| DELETE | `/m/idx-ai/voices/{id}` |  |  |
| PUT | `/m/idx-ai/voices/{id}` |  |  |

## `/m/idx-booking`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-booking/admin/booking/branches` |  |  |
| GET | `/m/idx-booking/admin/booking/professionals` |  |  |
| GET | `/m/idx-booking/admin/booking/provider` |  |  |
| PUT | `/m/idx-booking/admin/booking/provider` | provider |  |
| GET | `/m/idx-booking/admin/booking/reservations` |  |  |
| GET | `/m/idx-booking/admin/booking/services` |  |  |
| PUT | `/m/idx-booking/admin/booking/services/settings` |  |  |
| GET | `/m/idx-booking/admin/config/google-calendar-sync` |  |  |
| POST | `/m/idx-booking/admin/config/google-calendar-sync` | branchId, profileId, calendarId, calendarSummary, createMeet |  |
| DELETE | `/m/idx-booking/admin/config/google-calendar-sync/{id}` |  |  |
| PUT | `/m/idx-booking/admin/config/google-calendar-sync/{id}/toggle` | enabled |  |
| GET | `/m/idx-booking/admin/internal/agenda` |  |  |
| GET | `/m/idx-booking/admin/internal/availability` |  |  |
| POST | `/m/idx-booking/admin/internal/blocked-periods` |  |  |
| DELETE | `/m/idx-booking/admin/internal/blocked-periods/{id}` |  |  |
| GET | `/m/idx-booking/admin/internal/branches` |  |  |
| DELETE | `/m/idx-booking/admin/internal/branches/{id}` |  |  |
| GET | `/m/idx-booking/admin/internal/me` |  |  |
| POST | `/m/idx-booking/admin/internal/operation/accounts/{id}/charge` | paymentLines |  |
| POST | `/m/idx-booking/admin/internal/operation/attentions/{id}/finish` |  |  |
| POST | `/m/idx-booking/admin/internal/operation/call-next` | branchId, queueItemId |  |
| GET | `/m/idx-booking/admin/internal/operation/charge-settings` |  |  |
| PUT | `/m/idx-booking/admin/internal/operation/charge-settings` |  |  |
| POST | `/m/idx-booking/admin/internal/operation/check-in` | reservationId, code |  |
| GET | `/m/idx-booking/admin/internal/operation/overview` |  |  |
| GET | `/m/idx-booking/admin/internal/operation/queue` |  |  |
| POST | `/m/idx-booking/admin/internal/operation/queue` |  |  |
| POST | `/m/idx-booking/admin/internal/operation/queue/{id}/missed` | reason, leaveQueue |  |
| POST | `/m/idx-booking/admin/internal/operation/queue/{id}/restore` |  |  |
| POST | `/m/idx-booking/admin/internal/operation/queue/{id}/start-attention` | professionalId |  |
| GET | `/m/idx-booking/admin/internal/operation/reports` |  |  |
| DELETE | `/m/idx-booking/admin/internal/professionals/{id}` |  |  |
| DELETE | `/m/idx-booking/admin/internal/professionals/{id}/access` |  |  |
| POST | `/m/idx-booking/admin/internal/professionals/{id}/access` | email |  |
| POST | `/m/idx-booking/admin/internal/professionals/{id}/access/resend` |  |  |
| GET | `/m/idx-booking/admin/internal/professionals/{id}/schedule` |  |  |
| PUT | `/m/idx-booking/admin/internal/professionals/{id}/schedule` | inherit, days |  |
| PUT | `/m/idx-booking/admin/internal/professionals/{id}/services` | serviceIds |  |
| GET | `/m/idx-booking/admin/internal/reservations` |  |  |
| POST | `/m/idx-booking/admin/internal/reservations` |  |  |
| GET | `/m/idx-booking/admin/internal/reservations/{id}` |  |  |
| PUT | `/m/idx-booking/admin/internal/reservations/{id}` |  |  |
| POST | `/m/idx-booking/admin/internal/reservations/{id}/calendar-sync` |  |  |
| POST | `/m/idx-booking/admin/internal/reservations/{id}/transition` | status, reason |  |
| GET | `/m/idx-booking/admin/internal/schedules` |  |  |
| PUT | `/m/idx-booking/admin/internal/schedules` | branchId, days |  |
| DELETE | `/m/idx-booking/admin/internal/services/categories/{id}` |  |  |
| DELETE | `/m/idx-booking/admin/internal/services/{id}` |  |  |
| GET | `/m/idx-booking/admin/internal/settings` |  |  |
| PUT | `/m/idx-booking/admin/internal/settings` |  |  |

## `/m/idx-bsale`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| DELETE | `/m/idx-bsale/admin/config` |  |  |
| GET | `/m/idx-bsale/admin/config` |  |  |
| PATCH | `/m/idx-bsale/admin/config` |  |  |
| POST | `/m/idx-bsale/admin/config` |  |  |
| GET | `/m/idx-bsale/admin/config/offices` |  |  |
| POST | `/m/idx-bsale/admin/config/test` |  |  |

## `/m/idx-channel-meta`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| POST | `/m/idx-channel-meta/admin/channels/connect` |  |  |
| POST | `/m/idx-channel-meta/admin/channels/ig-test-connection` |  |  |
| POST | `/m/idx-channel-meta/admin/channels/messenger-test-connection` |  |  |
| GET | `/m/idx-channel-meta/admin/channels/oauth/assets/{id}` |  |  |
| POST | `/m/idx-channel-meta/admin/channels/oauth/assets/{id}/connect` | assetId |  |
| GET | `/m/idx-channel-meta/admin/channels/oauth/authorize` |  |  |
| GET | `/m/idx-channel-meta/admin/channels/setups/{id}/messaging` |  |  |
| GET | `/m/idx-channel-meta/admin/channels/setups/{id}/messaging/assets` |  |  |
| GET | `/m/idx-channel-meta/admin/channels/setups/{id}/messaging/connect` |  |  |
| GET | `/m/idx-channel-meta/admin/channels/setups/{id}/whatsapp` |  |  |
| GET | `/m/idx-channel-meta/admin/channels/whatsapp-embedded-signup-config` |  |  |
| POST | `/m/idx-channel-meta/admin/channels/whatsapp-embedded-signup/complete` |  |  |
| POST | `/m/idx-channel-meta/admin/channels/whatsapp-test-connection` |  |  |
| DELETE | `/m/idx-channel-meta/admin/channels/{id}` |  |  |
| POST | `/m/idx-channel-meta/admin/channels/{id}/whatsapp-template-media` |  |  |
| ? | `/m/idx-channel-meta/admin/channels/{id}/whatsapp-templates` |  |  |
| GET | `/m/idx-channel-meta/admin/channels/{id}/whatsapp-templates` |  |  |
| POST | `/m/idx-channel-meta/admin/channels/{id}/whatsapp-templates` |  |  |
| DELETE | `/m/idx-channel-meta/admin/channels/{id}/whatsapp-templates/{id}` |  |  |
| PUT | `/m/idx-channel-meta/admin/channels/{id}/whatsapp-templates/{id}` |  |  |
| GET | `/m/idx-channel-meta/admin/config` |  |  |
| PUT | `/m/idx-channel-meta/admin/config` |  |  |
| POST | `/m/idx-channel-meta/admin/config/test` |  |  |

## `/m/idx-channel-telegram`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| POST | `/m/idx-channel-telegram/admin/channels/connect` | …, clientId, botToken |  |
| POST | `/m/idx-channel-telegram/admin/channels/test-connection` |  |  |

## `/m/idx-channel-webhook`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-channel-webhook/admin/channels/{id}/deliveries` |  |  |
| GET | `/m/idx-channel-webhook/admin/channels/{id}/samples` |  |  |
| POST | `/m/idx-channel-webhook/admin/channels/{id}/samples/{id}/replay` |  |  |

## `/m/idx-channels`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-channels/client-connections/slots` |  | ✓ |
| DELETE | `/m/idx-channels/client-connections/{id}` |  |  |
| GET | `/m/idx-channels/client-connections/{id}/identifier` |  |  |
| POST | `/m/idx-channels/connect/{id}` |  |  |
| POST | `/m/idx-channels/connect/{id}/cleanup` |  |  |
| POST | `/m/idx-channels/connect/{id}/disconnect` |  |  |
| GET | `/m/idx-channels/connect/{id}/pairing-code` |  |  |
| GET | `/m/idx-channels/connect/{id}/recover` |  |  |
| POST | `/m/idx-channels/connect/{id}/recover` |  |  |
| GET | `/m/idx-channels/connect/{id}/timeline` |  |  |
| GET | `/m/idx-channels/connections` |  | ✓ |
| GET | `/m/idx-channels/connections/assign-to-responder` |  |  |
| GET | `/m/idx-channels/connections/team-reply-pause` |  |  |
| GET | `/m/idx-channels/connections/{id}` |  |  |
| GET | `/m/idx-channels/connections/{id}/bind` |  |  |
| GET | `/m/idx-channels/connections/{id}/instagram-replies` |  |  |
| GET | `/m/idx-channels/qr/{id}` |  |  |
| GET | `/m/idx-channels/remote-sessions/whatsapp-webjs` |  |  |
| POST | `/m/idx-channels/remote-sessions/whatsapp-webjs/{id}/claim` |  |  |
| GET | `/m/idx-channels/setups` |  |  |
| DELETE | `/m/idx-channels/setups/{id}` |  |  |
| GET | `/m/idx-channels/setups/{id}` |  |  |
| GET | `/m/idx-channels/setups/{id}/lite/start` |  |  |
| GET | `/m/idx-channels/setups/{id}/meta/event` |  |  |
| GET | `/m/idx-channels/status/{id}` |  |  |

## `/m/idx-crm`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-crm/admin/activities` |  |  |
| POST | `/m/idx-crm/admin/activities` | type, contactId, dealId, title, content, … |  |
| POST | `/m/idx-crm/admin/activities/bulk` | ids, patch |  |
| GET | `/m/idx-crm/admin/activities/tasks` |  | ✓ |
| DELETE | `/m/idx-crm/admin/activities/{id}` |  |  |
| PUT | `/m/idx-crm/admin/activities/{id}` |  |  |
| GET | `/m/idx-crm/admin/contacts` |  | ✓ |
| POST | `/m/idx-crm/admin/contacts` |  |  |
| POST | `/m/idx-crm/admin/contacts/bulk/ai-memory/clear` | ids |  |
| POST | `/m/idx-crm/admin/contacts/bulk/ai-state` | ids, paused |  |
| POST | `/m/idx-crm/admin/contacts/bulk/pipeline` | … |  |
| POST | `/m/idx-crm/admin/contacts/bulk/pipeline/undo` | token |  |
| POST | `/m/idx-crm/admin/contacts/bulk/update` | ids, … |  |
| GET | `/m/idx-crm/admin/contacts/export` |  |  |
| GET | `/m/idx-crm/admin/contacts/fields` |  |  |
| POST | `/m/idx-crm/admin/contacts/fields` |  |  |
| PUT | `/m/idx-crm/admin/contacts/fields/order` | fieldIds |  |
| PATCH | `/m/idx-crm/admin/contacts/fields/{id}` |  |  |
| POST | `/m/idx-crm/admin/contacts/import` | rows, options |  |
| POST | `/m/idx-crm/admin/contacts/import/preview` | filename, content |  |
| POST | `/m/idx-crm/admin/contacts/import/suggest` | headers, samples |  |
| POST | `/m/idx-crm/admin/contacts/import/validate` | rows, options |  |
| POST | `/m/idx-crm/admin/contacts/merge` | primaryId, secondaryId |  |
| DELETE | `/m/idx-crm/admin/contacts/{id}` |  |  |
| GET | `/m/idx-crm/admin/contacts/{id}` |  |  |
| PUT | `/m/idx-crm/admin/contacts/{id}` |  |  |
| POST | `/m/idx-crm/admin/contacts/{id}/ai-memory/clear` |  |  |
| PATCH | `/m/idx-crm/admin/contacts/{id}/ai-state` | paused |  |
| PATCH | `/m/idx-crm/admin/contacts/{id}/block` | blocked |  |
| GET | `/m/idx-crm/admin/contacts/{id}/context-summaries` |  |  |
| POST | `/m/idx-crm/admin/contacts/{id}/deal/stage` | stage |  |
| GET | `/m/idx-crm/admin/contacts/{id}/duplicates` |  |  |
| PATCH | `/m/idx-crm/admin/contacts/{id}/fields` | values |  |
| GET | `/m/idx-crm/admin/contacts/{id}/files` |  |  |
| PUT | `/m/idx-crm/admin/contacts/{id}/marks` | starred |  |
| GET | `/m/idx-crm/admin/contacts/{id}/partner` |  |  |
| GET | `/m/idx-crm/admin/contacts/{id}/timeline` |  |  |
| GET | `/m/idx-crm/admin/contacts/{id}/touches` |  |  |
| POST | `/m/idx-crm/admin/deals` | contactId, pipelineId, stageId, title, …, value, currency, ownerId, expectedCloseAt, tags |  |
| GET | `/m/idx-crm/admin/deals/board` |  | ✓ |
| POST | `/m/idx-crm/admin/deals/bulk` | ids, patch |  |
| POST | `/m/idx-crm/admin/deals/bulk/move` | ids, … |  |
| GET | `/m/idx-crm/admin/deals/ids` |  |  |
| DELETE | `/m/idx-crm/admin/deals/{id}` |  |  |
| GET | `/m/idx-crm/admin/deals/{id}` |  | ✓ |
| PUT | `/m/idx-crm/admin/deals/{id}` | pipelineId, stageId, ownerId, … |  |
| PUT | `/m/idx-crm/admin/deals/{id}/close` | status, … |  |
| PUT | `/m/idx-crm/admin/deals/{id}/reopen` |  |  |
| PUT | `/m/idx-crm/admin/deals/{id}/stage` | stageId |  |
| GET | `/m/idx-crm/admin/inbox` |  | ✓ |
| GET | `/m/idx-crm/admin/inbox/agent` |  |  |
| POST | `/m/idx-crm/admin/inbox/bulk/clear` | ids, strategy |  |
| POST | `/m/idx-crm/admin/inbox/bulk/marks` | ids, … |  |
| POST | `/m/idx-crm/admin/inbox/bulk/{id}` |  |  |
| GET | `/m/idx-crm/admin/inbox/compose/options` |  |  |
| GET | `/m/idx-crm/admin/inbox/counts` |  |  |
| GET | `/m/idx-crm/admin/inbox/lines` |  | ✓ |
| GET | `/m/idx-crm/admin/inbox/options` |  | ✓ |
| POST | `/m/idx-crm/admin/inbox/read-all` |  |  |
| POST | `/m/idx-crm/admin/inbox/read-all/{id}/undo` |  |  |
| GET | `/m/idx-crm/admin/inbox/snippets` |  | ✓ |
| POST | `/m/idx-crm/admin/inbox/snippets` |  |  |
| DELETE | `/m/idx-crm/admin/inbox/snippets/{id}` |  |  |
| PUT | `/m/idx-crm/admin/inbox/snippets/{id}` |  |  |
| POST | `/m/idx-crm/admin/inbox/threads` |  |  |
| GET | `/m/idx-crm/admin/inbox/{id}` |  | ✓ |
| PATCH | `/m/idx-crm/admin/inbox/{id}/assign` | assigneeId |  |
| POST | `/m/idx-crm/admin/inbox/{id}/assist` |  |  |
| POST | `/m/idx-crm/admin/inbox/{id}/clear` | strategy |  |
| POST | `/m/idx-crm/admin/inbox/{id}/followups` |  |  |
| PUT | `/m/idx-crm/admin/inbox/{id}/marks` |  |  |
| GET | `/m/idx-crm/admin/inbox/{id}/media/{id}` |  | ✓ |
| POST | `/m/idx-crm/admin/inbox/{id}/media/{id}/restore` |  |  |
| DELETE | `/m/idx-crm/admin/inbox/{id}/messages/{id}` |  |  |
| POST | `/m/idx-crm/admin/inbox/{id}/messages/{id}/revoke` |  |  |
| POST | `/m/idx-crm/admin/inbox/{id}/notes` | content |  |
| POST | `/m/idx-crm/admin/inbox/{id}/reply` | requestId, mode, … |  |
| POST | `/m/idx-crm/admin/inbox/{id}/reports` | requestId, reason |  |
| PATCH | `/m/idx-crm/admin/inbox/{id}/state` | state, … |  |
| POST | `/m/idx-crm/admin/inbox/{id}/template-reply` |  |  |
| POST | `/m/idx-crm/admin/inbox/{id}/voice-notes` |  |  |
| POST | `/m/idx-crm/admin/inbox/{id}/{id}` |  |  |
| GET | `/m/idx-crm/admin/pipelines` |  | ✓ |
| POST | `/m/idx-crm/admin/pipelines` |  |  |
| DELETE | `/m/idx-crm/admin/pipelines/{id}` |  |  |
| PUT | `/m/idx-crm/admin/pipelines/{id}` |  |  |
| POST | `/m/idx-crm/admin/pipelines/{id}/stages` |  |  |
| PUT | `/m/idx-crm/admin/pipelines/{id}/stages/order` | stageIds |  |
| DELETE | `/m/idx-crm/admin/pipelines/{id}/stages/{id}` |  |  |
| PATCH | `/m/idx-crm/admin/pipelines/{id}/stages/{id}` |  |  |
| POST | `/m/idx-crm/admin/pipelines/{id}/stages/{id}/move-deals` | toStageId, … |  |
| GET | `/m/idx-crm/admin/report/download` |  |  |
| POST | `/m/idx-crm/admin/smart-lists` |  |  |
| GET | `/m/idx-crm/admin/smart-lists/board` |  |  |
| GET | `/m/idx-crm/admin/smart-lists/contacts/{id}` |  |  |
| DELETE | `/m/idx-crm/admin/smart-lists/members/{id}` |  |  |
| PATCH | `/m/idx-crm/admin/smart-lists/members/{id}` |  |  |
| GET | `/m/idx-crm/admin/smart-lists/memberships` |  |  |
| DELETE | `/m/idx-crm/admin/smart-lists/{id}` |  |  |
| PATCH | `/m/idx-crm/admin/smart-lists/{id}` |  |  |
| GET | `/m/idx-crm/admin/smart-lists/{id}/members` |  |  |
| POST | `/m/idx-crm/admin/smart-lists/{id}/members` |  |  |
| GET | `/m/idx-crm/admin/smart-lists/{id}/preview` |  |  |
| POST | `/m/idx-crm/admin/smart-lists/{id}/run` | requestId |  |
| GET | `/m/idx-crm/admin/tags` |  | ✓ |
| POST | `/m/idx-crm/admin/tags` | name, color, description |  |
| POST | `/m/idx-crm/admin/tags/bulk` | contactIds, …, mode |  |
| PUT | `/m/idx-crm/admin/tags/contacts/{id}` | tagNames, mode |  |
| DELETE | `/m/idx-crm/admin/tags/{id}` |  |  |
| PUT | `/m/idx-crm/admin/tags/{id}` | name, color, … |  |
| POST | `/m/idx-crm/admin/tags/{id}/merge` | intoId |  |
| DELETE | `/m/idx-crm/providers/kommo/config` |  |  |
| GET | `/m/idx-crm/providers/kommo/config` |  |  |
| PUT | `/m/idx-crm/providers/kommo/config` | subdomain, … |  |
| POST | `/m/idx-crm/providers/kommo/config/test` |  |  |
| POST | `/m/idx-crm/providers/kommo/config/{id}` |  |  |
| DELETE | `/m/idx-crm/providers/pilot/config` |  |  |
| GET | `/m/idx-crm/providers/pilot/config` |  |  |
| PUT | `/m/idx-crm/providers/pilot/config` | apiBaseUrl, username, password, … |  |
| POST | `/m/idx-crm/providers/pilot/config/sync` |  |  |
| POST | `/m/idx-crm/providers/pilot/config/test` |  |  |
| POST | `/m/idx-crm/providers/pilot/config/{id}` |  |  |

## `/m/idx-developer`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-developer/admin/claims` |  |  |
| POST | `/m/idx-developer/admin/claims` |  |  |
| DELETE | `/m/idx-developer/admin/claims/{id}` |  |  |
| PATCH | `/m/idx-developer/admin/claims/{id}` | status, notes |  |
| GET | `/m/idx-developer/admin/clients/{id}/overview` |  |  |
| GET | `/m/idx-developer/admin/clients/{id}/plugins` |  |  |
| DELETE | `/m/idx-developer/admin/clients/{id}/plugins/{id}` |  |  |
| PATCH | `/m/idx-developer/admin/clients/{id}/plugins/{id}/activation` | enabled |  |
| PATCH | `/m/idx-developer/admin/clients/{id}/plugins/{id}/config` | config |  |
| GET | `/m/idx-developer/admin/clients/{id}/themes` |  |  |
| PATCH | `/m/idx-developer/admin/clients/{id}/themes/{id}` | themeId |  |
| GET | `/m/idx-developer/admin/plugins/{id}/logs` |  |  |
| POST | `/m/idx-developer/admin/plugins/{id}/publish` |  |  |
| POST | `/m/idx-developer/admin/plugins/{id}/publish-internal` |  |  |
| POST | `/m/idx-developer/admin/plugins/{id}/repair` |  |  |
| GET | `/m/idx-developer/admin/plugins/{id}/versions` |  |  |
| GET | `/m/idx-developer/admin/review-queue` |  |  |
| POST | `/m/idx-developer/admin/review-queue/{id}/approve` | notes |  |
| POST | `/m/idx-developer/admin/review-queue/{id}/reject` | notes |  |
| DELETE | `/m/idx-developer/admin/themes/{id}` |  |  |
| PATCH | `/m/idx-developer/admin/themes/{id}` | settings |  |
| POST | `/m/idx-developer/admin/themes/{id}/hot-swap` |  |  |
| GET | `/m/idx-developer/admin/themes/{id}/logs` |  |  |
| POST | `/m/idx-developer/admin/themes/{id}/publish` |  |  |
| POST | `/m/idx-developer/admin/themes/{id}/review/retry` |  |  |
| GET | `/m/idx-developer/admin/themes/{id}/versions` |  |  |
| GET | `/m/idx-developer/admin/{id}` |  |  |
| POST | `/m/idx-developer/admin/{id}` |  |  |
| GET | `/m/idx-developer/admin/{id}/{id}` |  |  |

## `/m/idx-ecommerce`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-ecommerce/admin/categories` |  |  |
| POST | `/m/idx-ecommerce/admin/categories` |  |  |
| POST | `/m/idx-ecommerce/admin/categories/reorder` | parentId, orderedIds |  |
| DELETE | `/m/idx-ecommerce/admin/categories/{id}` |  |  |
| PUT | `/m/idx-ecommerce/admin/categories/{id}` |  |  |
| GET | `/m/idx-ecommerce/admin/newsletter/subscribers` |  |  |
| GET | `/m/idx-ecommerce/admin/orders` |  |  |
| GET | `/m/idx-ecommerce/admin/orders/stats` |  | ✓ |
| GET | `/m/idx-ecommerce/admin/orders/{id}` |  | ✓ |
| PUT | `/m/idx-ecommerce/admin/orders/{id}/status` |  |  |
| GET | `/m/idx-ecommerce/admin/payment-config` |  |  |
| PUT | `/m/idx-ecommerce/admin/payment-config` | bankName, accountHolder, accountNumber, accountAlias, accountType, instructions, bankTransferEnabled, cashOnDelivery |  |
| GET | `/m/idx-ecommerce/admin/products` |  | ✓ |
| DELETE | `/m/idx-ecommerce/admin/products/{id}` |  |  |
| GET | `/m/idx-ecommerce/admin/products/{id}` |  |  |
| GET | `/m/idx-ecommerce/admin/products/{id}/questions` |  |  |
| GET | `/m/idx-ecommerce/admin/reviews` |  |  |
| PUT | `/m/idx-ecommerce/admin/reviews/{id}` | status |  |
| GET | `/m/idx-ecommerce/admin/shipping-zones` |  |  |
| POST | `/m/idx-ecommerce/admin/shipping-zones` |  |  |
| GET | `/m/idx-ecommerce/admin/shipping-zones/catalog` |  |  |
| DELETE | `/m/idx-ecommerce/admin/shipping-zones/{id}` |  |  |
| PUT | `/m/idx-ecommerce/admin/shipping-zones/{id}` |  |  |
| GET | `/m/idx-ecommerce/admin/store/customers` |  |  |
| GET | `/m/idx-ecommerce/admin/store/summary` |  | ✓ |

## `/m/idx-enigma-apis`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| POST | `/m/idx-enigma-apis/admin/test` |  |  |

## `/m/idx-external-inbox`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-external-inbox/admin/integrations` |  |  |
| POST | `/m/idx-external-inbox/admin/integrations` |  |  |
| GET | `/m/idx-external-inbox/admin/integrations/{id}` |  |  |
| PATCH | `/m/idx-external-inbox/admin/integrations/{id}` |  |  |
| GET | `/m/idx-external-inbox/admin/integrations/{id}/deliveries` |  |  |
| POST | `/m/idx-external-inbox/admin/integrations/{id}/rotate-token` |  |  |
| POST | `/m/idx-external-inbox/admin/integrations/{id}/rotate-webhook-secret` |  |  |
| GET | `/m/idx-external-inbox/admin/simplifies/branches` |  |  |

## `/m/idx-google-workspace`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-google-workspace/admin/calendars` |  |  |
| POST | `/m/idx-google-workspace/admin/docs/inspect` | …, documentId |  |
| POST | `/m/idx-google-workspace/admin/drive/folders/inspect` | …, folderId |  |
| POST | `/m/idx-google-workspace/admin/drive/items/search` | … |  |
| POST | `/m/idx-google-workspace/admin/forms/inspect` | …, formId |  |
| POST | `/m/idx-google-workspace/admin/oauth/start` | scope, … |  |
| GET | `/m/idx-google-workspace/admin/profiles` |  |  |
| POST | `/m/idx-google-workspace/admin/profiles/service-account` | name, serviceAccountJson, …, supportsSharedDrives |  |
| DELETE | `/m/idx-google-workspace/admin/profiles/{id}` |  |  |
| POST | `/m/idx-google-workspace/admin/profiles/{id}/disconnect` |  |  |
| PUT | `/m/idx-google-workspace/admin/profiles/{id}/service-account` | … |  |
| GET | `/m/idx-google-workspace/admin/scopes` |  |  |
| POST | `/m/idx-google-workspace/admin/sheets/inspect` | …, spreadsheetId |  |
| POST | `/m/idx-google-workspace/admin/validate` | … |  |
| GET | `/m/idx-google-workspace/brand/config` |  |  |
| PUT | `/m/idx-google-workspace/brand/config/credentials` | oauthClientId, oauthClientSecret, browserApiKey, signInEnabled, signInClientId, signInIosClientId |  |
| POST | `/m/idx-google-workspace/brand/config/disconnect` |  |  |

## `/m/idx-highlevel`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| DELETE | `/m/idx-highlevel/admin/config` |  |  |
| GET | `/m/idx-highlevel/admin/config` |  |  |
| POST | `/m/idx-highlevel/admin/config` | apiKey, locationId |  |
| PATCH | `/m/idx-highlevel/admin/config/agenda-sync` | mode, … |  |
| PATCH | `/m/idx-highlevel/admin/config/calendar` | calendarId |  |
| GET | `/m/idx-highlevel/admin/config/calendars` |  |  |
| GET | `/m/idx-highlevel/admin/config/custom-fields` |  |  |
| PUT | `/m/idx-highlevel/admin/config/custom-fields` | mappings |  |
| GET | `/m/idx-highlevel/admin/config/oauth/authorize` |  |  |
| PATCH | `/m/idx-highlevel/admin/config/pipeline` | pipelineId |  |
| GET | `/m/idx-highlevel/admin/config/pipelines` |  |  |
| PUT | `/m/idx-highlevel/admin/config/tag-rules` | rules |  |
| POST | `/m/idx-highlevel/admin/config/test` |  |  |
| GET | `/m/idx-highlevel/admin/configs` |  |  |
| POST | `/m/idx-highlevel/admin/configs` |  |  |
| GET | `/m/idx-highlevel/brand/config` |  |  |
| PATCH | `/m/idx-highlevel/brand/config/branding` |  |  |
| PUT | `/m/idx-highlevel/brand/config/credentials` | oauthClientId, oauthClientSecret, redirectUri |  |
| GET | `/m/idx-highlevel/brand/config/oauth/authorize` |  |  |
| POST | `/m/idx-highlevel/brand/config/test` |  |  |

## `/m/idx-mercadolibre`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| POST | `/m/idx-mercadolibre/admin/sync` |  |  |

## `/m/idx-profitability`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-profitability/admin/costs` |  |  |
| GET | `/m/idx-profitability/admin/costs/export.csv` |  |  |
| POST | `/m/idx-profitability/admin/costs/import` | csv |  |
| POST | `/m/idx-profitability/admin/costs/import/confirm` | importId |  |
| DELETE | `/m/idx-profitability/admin/costs/{id}` |  |  |
| PUT | `/m/idx-profitability/admin/costs/{id}` | cost |  |
| GET | `/m/idx-profitability/admin/costs/{id}/history` |  |  |
| DELETE | `/m/idx-profitability/admin/rules` |  |  |
| GET | `/m/idx-profitability/admin/rules` |  |  |
| PUT | `/m/idx-profitability/admin/rules` |  |  |
| GET | `/m/idx-profitability/admin/sales` |  |  |
| GET | `/m/idx-profitability/admin/summary` |  |  |

## `/m/idx-shopify`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| DELETE | `/m/idx-shopify/admin/config` |  |  |
| GET | `/m/idx-shopify/admin/config` |  |  |
| POST | `/m/idx-shopify/admin/config/prepare` |  |  |
| POST | `/m/idx-shopify/admin/config/sync` |  |  |
| POST | `/m/idx-shopify/admin/config/test` |  |  |
| GET | `/m/idx-shopify/oauth/start` |  |  |

## `/m/idx-simplifies-admin`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| DELETE | `/m/idx-simplifies-admin/admin/config` |  |  |
| GET | `/m/idx-simplifies-admin/admin/config` |  |  |
| POST | `/m/idx-simplifies-admin/admin/config` |  |  |
| POST | `/m/idx-simplifies-admin/admin/config/test` |  |  |

## `/m/idx-simplifies-booking`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-simplifies-booking/admin/config` |  |  |
| POST | `/m/idx-simplifies-booking/admin/config` |  |  |
| PUT | `/m/idx-simplifies-booking/admin/config` | apiBaseUrl, countryCode, locale, emailRequired, allowNoPreference |  |
| POST | `/m/idx-simplifies-booking/admin/config/test` | bookingApiUrl |  |
| GET | `/m/idx-simplifies-booking/admin/connections` |  |  |
| PUT | `/m/idx-simplifies-booking/admin/connections` | connections |  |
| POST | `/m/idx-simplifies-booking/admin/connections/test` |  |  |
| PUT | `/m/idx-simplifies-booking/admin/data-source-override` | enabled |  |
| GET | `/m/idx-simplifies-booking/admin/data-source-state` |  |  |
| POST | `/m/idx-simplifies-booking/admin/data-source-sync` |  |  |
| GET | `/m/idx-simplifies-booking/services` |  |  |

## `/m/idx-simplifies-store`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/idx-simplifies-store/admin/branches` |  |  |
| GET | `/m/idx-simplifies-store/admin/config` |  |  |
| POST | `/m/idx-simplifies-store/admin/config` |  |  |
| POST | `/m/idx-simplifies-store/admin/config/disconnect` |  |  |
| POST | `/m/idx-simplifies-store/admin/config/test` |  |  |
| GET | `/m/idx-simplifies-store/admin/products` |  |  |
| GET | `/m/idx-simplifies-store/admin/stores` |  |  |

## `/m/idx-tiendanube`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| DELETE | `/m/idx-tiendanube/admin/config` |  |  |
| GET | `/m/idx-tiendanube/admin/config` |  |  |
| PATCH | `/m/idx-tiendanube/admin/config/addons` | addons |  |
| GET | `/m/idx-tiendanube/brand/config` |  |  |
| PUT | `/m/idx-tiendanube/brand/config/credentials` | appId, clientSecret |  |
| POST | `/m/idx-tiendanube/brand/config/disconnect` |  |  |
| POST | `/m/idx-tiendanube/config/sync/run` |  |  |
| GET | `/m/idx-tiendanube/oauth/start` |  |  |

## `/m/{id}`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/m/{id}/admin/{id}` |  | ✓ |

## `/mail`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/mail/preferences` |  |  |
| PUT | `/mail/preferences` | marketing |  |

## `/notifications`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/notifications` |  | ✓ |
| POST | `/notifications/{id}/read` |  |  |

## `/operator`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/operator/actions/{id}` |  |  |
| POST | `/operator/actions/{id}/cancel` |  |  |
| POST | `/operator/actions/{id}/confirm` |  |  |
| POST | `/operator/actions/{id}/undo` |  |  |
| GET | `/operator/authorizations/{id}` |  |  |
| POST | `/operator/authorizations/{id}/{id}` |  |  |
| GET | `/operator/connections` |  |  |
| DELETE | `/operator/connections/{id}` |  |  |
| GET | `/operator/conversation` |  |  |
| POST | `/operator/conversation/messages` |  |  |
| POST | `/operator/conversation/new` |  |  |
| POST | `/operator/voice/transcribe` |  |  |

## `/partners`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/partners/simplifies/links` |  |  |
| POST | `/partners/simplifies/links` |  |  |
| DELETE | `/partners/simplifies/links/{id}` |  |  |
| GET | `/partners/simplifies/links/{id}` |  |  |
| GET | `/partners/simplifies/links/{id}/agenda` |  |  |
| POST | `/partners/simplifies/links/{id}/booking/{id}` |  |  |
| GET | `/partners/simplifies/links/{id}/branch-channels` |  |  |
| PUT | `/partners/simplifies/links/{id}/branch-channels` | branches |  |
| DELETE | `/partners/simplifies/links/{id}/inbox-token` |  |  |
| POST | `/partners/simplifies/links/{id}/inbox-token` |  |  |
| POST | `/partners/simplifies/links/{id}/inbox-token/promote` | graceHours |  |
| POST | `/partners/simplifies/links/{id}/status` |  |  |
| POST | `/partners/simplifies/links/{id}/sync` |  |  |
| POST | `/partners/simplifies/native/embed-session` |  |  |
| POST | `/partners/simplifies/redeem` | code |  |
| GET | `/partners/simplifies/settings` |  |  |
| PUT | `/partners/simplifies/settings` |  |  |

## `/push`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/push/public-key` |  |  |
| DELETE | `/push/subscriptions` | endpoint |  |
| POST | `/push/subscriptions` | endpoint, expirationTime, keys |  |

## `/store-app`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/store-app/meta/entry` |  |  |

## `/tenant`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/tenant/geo` |  |  |
| GET | `/tenant/info` |  | ✓ |
| GET | `/tenant/landing` |  | ✓ |
| GET | `/tenant/plans` |  |  |

## `/upload`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| POST | `/upload` |  |  |

## `/workflow-runs`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/workflow-runs` |  |  |
| GET | `/workflow-runs/{id}/timeline` |  |  |

## `/workflows`

| Método | Ruta | Campos del cuerpo | Vivo |
|---|---|---|---|
| GET | `/workflows` |  |  |
| POST | `/workflows` | name, description, definition |  |
| DELETE | `/workflows/{id}` |  |  |
| GET | `/workflows/{id}` |  |  |
| PUT | `/workflows/{id}` |  |  |
| POST | `/workflows/{id}/activate` |  |  |
| POST | `/workflows/{id}/communication-mode` | mode |  |
| POST | `/workflows/{id}/copy` | targetClientId, … |  |
| GET | `/workflows/{id}/enrollments` |  |  |
| POST | `/workflows/{id}/enrollments` | …, contactIds |  |
| GET | `/workflows/{id}/internal-storage` |  |  |
| DELETE | `/workflows/{id}/internal-storage/by-path/{id}` |  |  |
| POST | `/workflows/{id}/internal-storage/upload` |  |  |
| GET | `/workflows/{id}/notification-assignees` |  |  |
| GET | `/workflows/{id}/notification-directories` |  |  |
| GET | `/workflows/{id}/notification-recipients` |  |  |
| POST | `/workflows/{id}/pause` |  |  |
| POST | `/workflows/{id}/run` |  |  |
| POST | `/workflows/{id}/test` | testMessage, … |  |
| GET | `/workflows/{id}/versions` |  |  |
