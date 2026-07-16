# MECAJATO

Sistema web de gestão para oficina mecânica e estética automotiva, desenvolvido em Django. Cobre o fluxo completo do negócio: cadastro de clientes e carros, abertura e acompanhamento de serviços (manutenção mecânica e lavagem), agendamento, controle de funcionários, controle de acesso por papel, relatório financeiro e um link público para o cliente acompanhar o status do próprio carro.

## Funcionalidades

**Clientes e carros**
- Cadastro, edição e exclusão (soft-delete) de clientes e seus carros
- Validação de dados (placa no padrão Brasil/Mercosul, ano do veículo, CPF, e-mail)
- Log de auditoria de alterações e exclusões
- Busca rápida de carro por placa

**Serviços**
- Abertura de serviço vinculado a um cliente/carro, com categoria de manutenção mecânica e/ou tipo de lavagem (Simples, Premium, Diamante)
- Controle de funcionários responsáveis por cada serviço, separado de quem opera o sistema
- Adição de itens extras a um serviço já aberto
- Upload de fotos do serviço
- Cancelamento e finalização de serviço, com cálculo automático do preço total
- Geração de Ordem de Serviço (OS) em PDF
- Link público (sem login) para o cliente acompanhar o status do próprio carro
- Histórico de manutenções por carro

**Agenda e relatórios**
- Agendamento de horário de entrada, com conversão direta em serviço (sem redigitar dados do cliente/carro)
- Lembrete de agendamentos do dia na página inicial e no menu
- Dashboard com indicadores da semana (clientes novos, faturamento)
- Relatório financeiro por período (serviços finalizados, categorias mais realizadas)

**Acesso e segurança**
- Autenticação obrigatória em todo o sistema (exceto a página pública de acompanhamento)
- Login, logout e recuperação de senha com telas próprias
- Papéis com permissões distintas: **Atendentes** (operação do dia a dia) e **Gerentes** (acesso extra a cancelamento de serviço e relatório financeiro)

**Qualidade**
- Testes automatizados cobrindo regras de negócio (CPF, cadastro/exclusão de cliente, cálculo de preço, cancelar/finalizar serviço, conversão de agendamento)

## Stack

- Python / Django 5.2
- SQLite
- Bootstrap 4 + Boxicons
- fpdf2 (geração de PDF) e Pillow (upload de imagens)

## Como rodar o projeto

1. Clone o repositório e entre na pasta:
   ```bash
   git clone <url-do-repositorio>
   cd mecajato
   ```

2. Crie e ative um ambiente virtual:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Copie o arquivo de variáveis de ambiente de exemplo e ajuste se quiser:
   ```bash
   cp .env.example .env
   ```

5. Aplique as migrations:
   ```bash
   python3 manage.py migrate
   ```

6. Crie um superusuário (necessário pra logar, já que o login é obrigatório em todo o site):
   ```bash
   python3 manage.py createsuperuser
   ```

7. Rode o servidor:
   ```bash
   python3 manage.py runserver
   ```

8. Acesse `http://127.0.0.1:8000/` no navegador.

## Rodando os testes

```bash
python3 manage.py test
```

## Aviso

Este é um projeto de portfólio/estudo — não está em produção. As configurações padrão em `.env.example` são de desenvolvimento; `SECRET_KEY`, `DEBUG` e `ALLOWED_HOSTS` são lidos de variáveis de ambiente (veja `mecajato/settings.py`).
