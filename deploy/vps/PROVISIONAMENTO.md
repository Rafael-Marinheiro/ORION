# Publicar o ORION na VPS, ao lado do ARPI-IMOB

Estado verificado do servidor em 07/12/2026, antes de qualquer mudança.

## O que já existe na máquina

| | |
|---|---|
| Host | `129.121.37.0`, SSH na porta **22022** (não na 22) |
| Sistema | Ubuntu 22.04.5 LTS |
| Recursos | 4 vCPU · 7,8 GB RAM (≈1 GB em uso) · 196 GB (159 GB livres) · 2 GB de swap |
| Borda | **Caddy** (`vps-caddy-1`), dono das portas 80 e 443 |
| ARPI-IMOB | `vps-backend-1` (Spring, 8080 interno) e `vps-postgres-1` (Postgres 16, interno) |
| Projeto | `/opt/arpi-imob`, pilha de produção em `ops/vps/` |
| Proteções | fail2ban ativo, auditd, endurecimento do histórico de root |
| Backup | cron diário via rclone: ARPI às 03:00, ORION às 03:10 (ver seção 8) |

O ORION **não** sobe um segundo proxy. O Caddy que já está lá ganha um bloco
de site, e a pilha do ORION entra na mesma rede para que ele a alcance.

## Duas armadilhas que só aparecem no dia do deploy

**1. O TLS não é Let's Encrypt.** A topologia prevê o firewall da VPS restrito
aos IPs da Cloudflare, e os validadores do Let's Encrypt não estão nessa lista:
o desafio HTTP-01 chega de um IP bloqueado e a emissão falha em laço. O ARPI usa
certificado de origem da Cloudflare, e o dele cobre apenas `*.arpi-imob.com.br`
— **não serve para o orionsimulador.com.br**. É preciso emitir um certificado
de origem novo.

**2. O firewall não está onde a documentação procura — mas existe.** `ufw` está
inativo e a cadeia `DOCKER-USER` está vazia, que são os dois lugares que a
documentação do ARPI cita. O que estava escrito aqui, de que "na prática o
servidor aceita 80 e 443 de qualquer origem", é **falso**: a restrição está na
rede do provedor de hospedagem, acima da VPS. Sondado de fora em 09/12/2026, de
uma máquina comum:

| porta | de um endereço qualquer | pela Cloudflare |
|---|---|---|
| 80 | sem resposta | — |
| 443 | sem resposta | 200 |
| 8000 | sem resposta | — |
| 22022 (SSH) | aberta | — |

O que isso muda na prática:

- A armadilha 1 se confirma por medição, e não só por planejamento: a porta 80
  realmente não é alcançável fora da Cloudflare, então o desafio HTTP-01 do
  Let's Encrypt não chega. Certificado de origem é a escolha certa, não um
  contorno.
- **Não ligar `ufw` nem escrever em `DOCKER-USER` acreditando que falta
  proteção.** Filtrar duas vezes esconde qual camada derrubou o tráfego no dia em
  que algo parar, e o SSH desta máquina está fora do padrão, na **22022**: uma
  regra escrita sem contar com isso tranca o acesso ao servidor.

**Limite desta verificação:** foi sondada de um único endereço. "Sem resposta
para mim" é compatível com "liberado só para a Cloudflare", mas não prova. A
lista de origens permitidas está no painel do provedor e não foi lida. Antes de
tratar isso como controle de segurança conferido, ver lá quais faixas estão
liberadas e se correspondem às que a Cloudflare publica em
https://www.cloudflare.com/ips/.

## Passos

### 1. Domínio para a Cloudflare

O `orionsimulador.com.br` está hoje nos nameservers padrão do registro.br
(`a.auto.dns.br`, `b.auto.dns.br`) e sem registro A.

1. Adicionar o domínio na Cloudflare; ela devolve dois nameservers.
   **Feito em 08/12/2026**: zona criada no plano Free, conta
   `d1a4a02d06443b5740aaf6382ccec45c`. Os registros MX, SPF e DMARC que já
   existiam no registro.br foram importados, então o e-mail do domínio não
   quebra na troca. Nameservers atribuídos:

   ```
   eve.ns.cloudflare.com
   sam.ns.cloudflare.com
   ```

2. No registro.br, trocar para "utilizar outros servidores DNS" e informar os
   dois nomes acima, removendo `a.auto.dns.br` e `b.auto.dns.br`. Se o DNSSEC
   estiver ligado no registro.br, desligá-lo antes. A propagação costuma levar
   de minutos a horas; a zona na Cloudflare só sai de "Pending" depois dela, e
   **o certificado de origem do passo 2 só pode ser emitido com a zona ativa**
   (a tentativa em 08/12/2026 falhou com "Failed to validate requested
   hostname").
3. Na Cloudflare, criar os registros com o **proxy ligado** (nuvem laranja):
   - `A` `orionsimulador.com.br` → `129.121.37.0`
   - `CNAME` `www` → `orionsimulador.com.br`
4. SSL/TLS > Overview: **Full (strict)**. Em "Flexible" a Cloudflare falaria
   HTTP com a origem e o trecho Cloudflare→VPS passaria em claro pela internet,
   carregando cookie de sessão de aluno junto.

### 2. Certificado de origem

Cloudflare > SSL/TLS > Origin Server > Create Certificate, cobrindo
`orionsimulador.com.br` e `*.orionsimulador.com.br`. Gravar na VPS:

```
/opt/arpi-imob/certs/orion-origin.pem
/opt/arpi-imob/certs/orion-origin.key
```

(É a pasta que o contêiner do Caddy já monta em `/etc/caddy/certs`.)
Permissão da chave: `chmod 600`.

### 3. Código e configuração

```
mkdir -p /opt/orion && cd /opt/orion
git clone https://github.com/Rafael-Marinheiro/ORION.git .
cp deploy/vps/.env.prod.example deploy/vps/.env.prod
chmod 600 deploy/vps/.env.prod
```

Preencher `DJANGO_SECRET_KEY` e `POSTGRES_PASSWORD` no `.env.prod`.

### 4. Conferir o nome da rede do Caddy

O `docker-compose.prod.yml` assume que a rede externa se chama `vps_default`.
Confirmar antes de subir:

```
docker inspect vps-caddy-1 -f '{{range $k,$v := .NetworkSettings.Networks}}{{$k}} {{end}}'
```

Se o nome for outro, corrigir o campo `name:` da rede `borda` no compose.

### 5. Subir a pilha

```
cd /opt/orion/deploy/vps
docker compose -f docker-compose.prod.yml --env-file .env.prod -p orion up -d --build
docker compose -p orion ps
docker compose -p orion logs -f web
```

O `deploy/start.sh` roda `migrate`, `seed_dados_base` e `collectstatic` na
subida, e só então entrega ao Gunicorn.

### 6. Caddy

Acrescentar o conteúdo de `deploy/vps/Caddyfile.orion` ao final de
`/opt/arpi-imob/ops/vps/Caddyfile`, sem tocar no bloco do ARPI. Validar e
recarregar — o `reload` não derruba o ARPI:

```
docker exec vps-caddy-1 caddy validate --config /etc/caddy/Caddyfile
docker exec vps-caddy-1 caddy reload --config /etc/caddy/Caddyfile
```

### 7. Contas e turma de demonstração

```
docker compose -p orion exec web python manage.py createsuperuser
docker compose -p orion exec web python manage.py seed_jogo_simulado
```

### 8. Backup — não esquecer

O cron das 03:00 só faz backup do ARPI. O RNF-06 do ORION pede backup diário.

**Feito em 08/12/2026**: `deploy/vps/run-backup-cron.sh` faz dump do Postgres,
confere a integridade com `pg_restore --list`, cifra o `.env.prod` e arquiva o
volume `orion_media`, enviando tudo para `s3backup:arpi-imob-prod/backups/orion`.
O cron roda às 03:10, e não às 03:00, para não disputar disco e link com o
backup do ARPI:

```cron
10 3 * * * RCLONE_CONFIG=/root/.config/rclone/rclone.conf bash /opt/orion/deploy/vps/run-backup-cron.sh >> /var/log/orion-backup.log 2>&1
```

Primeira execução conferida no destino: `orion-db`, `orion-env` e `orion-media`
com o mesmo carimbo de hora. O script usa `rclone copy` arquivo a arquivo e
nunca `rclone sync`: a credencial não tem `s3:ListBucket` no raiz do bucket.

Era essa mesma falta de permissão que fazia o passo de storage do ARPI falhar
toda noite desde que foi criado. **Corrigido em 09/12/2026**, no repositório do
ARPI (commit `c46427f`): não é preciso listar o bucket para saber o que há nele,
porque o banco guarda a chave de cada arquivo. A consulta é gerada a partir do
`information_schema`, então uma coluna `*_storage_key` nova entra no backup
sozinha, e `rclone copy --files-from --no-traverse` busca arquivo por arquivo com
`GetObject`, sem listar nada. O tar das fotos passou a ficar no disco da VPS e a
subir junto com o dump: 46 arquivos, 5,4 MB, conferidos no destino.

## Verificação depois de publicar

- [ ] `https://orionsimulador.com.br` abre com CSS, JS e imagens (sem isso, o
      `collectstatic` ou o WhiteNoise falharam).
- [ ] O login funciona — se der 403, falta o domínio em `DJANGO_CSRF_TRUSTED_ORIGINS`.
- [ ] Não há laço de redirecionamento — se houver, o `X-Forwarded-Proto` não
      está chegando ao Django.
- [ ] `https://api.arpi-imob.com.br/actuator/health` continua respondendo: a
      mudança no Caddy não pode ter afetado o ARPI.
- [ ] `docker stats` com a turma simulada carregada mostra o ORION dentro dos
      limites (2 CPU / 2 GB) e o ARPI sem degradação.
