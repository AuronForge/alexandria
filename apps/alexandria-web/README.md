# Alexandria Web (`@alexandria/web`)

Módulo Web desacoplado da **Alexandria *by AuronForge***, preparado para extração em repositório independente (`alexandria-web`).

## Como rodar
Com o `alexandria-core` rodando (padrão `http://127.0.0.1:8787`):

```bash
ALEXANDRIA_CORE_URL=http://127.0.0.1:8787 PORT=3087 node --experimental-strip-types apps/alexandria-web/src/server.ts
```
