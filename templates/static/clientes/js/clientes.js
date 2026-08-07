function limitar_cpf(input) {
    input.value = input.value.replace(/\D/g, '').slice(0, 11)
}

function add_carro() {

    container = document.getElementById("form-carro")

    html = `
        <br>
        <div class='row'>
            <div class='col-md'>
                <input type='text' placeholder='carro' class='form-control' name='carro'>
            </div>
            <div class='col-md'>
                <input type='text' placeholder='Placa' class='form-control' name='placa'>
            </div>
            <div class='col-md'>
                <input type='number' placeholder='Ano' class='form-control' name='ano' min="1900" max="2100">
            </div>
        </div>
    `
    container.insertAdjacentHTML("beforeend", html)
}

function exibir_form(tipo) {

    add_cliente = document.getElementById('adicionar-cliente')
    att_cliente = document.getElementById('att_cliente')
    listar_clientes = document.getElementById('listar-clientes')

    add_cliente.style.display = "none"
    att_cliente.style.display = "none"
    listar_clientes.style.display = "none"

    if (tipo == "1") {
        add_cliente.style.display = "block"
    } else if (tipo == "2") {
        att_cliente.style.display = "block"
    } else if (tipo == "3") {
        listar_clientes.style.display = "block"
    }

    abas = document.querySelectorAll('#abas-clientes .nav-link')
    abas.forEach(function (aba) {
        aba.classList.toggle('active', aba.dataset.tipo == tipo)
    })
}

function dados_cliente() {
    cliente = document.getElementById('cliente-select')

    if (!cliente.value) {
        return
    }

    csrf_token = document.querySelector('input[name=csrfmiddlewaretoken]').value

    data = new FormData()
    data.append('id_cliente', cliente.value)

    fetch("/clientes/atualiza-cliente/", {
        method: "POST",
        headers: {
            "X-CSRFToken": csrf_token,

        },
        body: data
    }).then(function (response) {
        return response.json()
    }).then(function (data) {

        document.getElementById('form_att-cliente').style.display = "block"

        campos = data['cliente']['fields']

        nome = document.getElementById('nome')
        nome.value = campos['nome']

        sobrenome = document.getElementById('sobrenome')
        sobrenome.value = campos['sobrenome']

        cpf = document.getElementById('cpf')
        cpf.value = campos['cpf']

        email = document.getElementById('email')
        email.value = campos['email']

        telefone = document.getElementById('telefone')
        telefone.value = campos['telefone']

        render_carros(data['carros'])
    })
}

function criar_campo_carro(campo, placeholder, valor) {
    col = document.createElement('div')
    col.className = 'col-md'

    input = document.createElement('input')
    input.type = campo === 'ano' ? 'number' : 'text'
    if (campo === 'ano') {
        input.min = 1900
        input.max = 2100
    }
    input.placeholder = placeholder
    input.className = 'form-control'
    input.value = valor
    input.dataset.campo = campo

    col.appendChild(input)
    return col
}

function criar_acoes_carro() {
    col = document.createElement('div')
    col.className = 'col-md acoes-carro'

    salvar = document.createElement('button')
    salvar.type = 'button'
    salvar.className = 'btn-salvar-carro'
    salvar.textContent = 'Salvar'
    salvar.onclick = function () {
        salvar_carro(this)
    }

    col.appendChild(salvar)

    if (podeExcluirCarro) {
        excluir = document.createElement('button')
        excluir.type = 'button'
        excluir.className = 'btn-excluir-carro'
        excluir.textContent = 'Excluir'
        excluir.onclick = function () {
            excluir_carro(this)
        }
        col.appendChild(excluir)
    }

    return col
}

function criar_linha_carro(carroId, valores) {
    row = document.createElement('div')
    row.className = 'row'
    row.dataset.carroId = carroId

    row.appendChild(criar_campo_carro('carro', 'Carro', valores['carro']))
    row.appendChild(criar_campo_carro('placa', 'Placa', valores['placa']))
    row.appendChild(criar_campo_carro('ano', 'Ano', valores['ano']))
    row.appendChild(criar_acoes_carro())

    return row
}

function render_carros(carros) {
    container = document.getElementById('carros-att-cliente')
    container.innerHTML = ""

    carros.forEach(function (carro) {
        row = criar_linha_carro(carro['id'], carro['fields'])
        container.appendChild(row)
        container.appendChild(document.createElement('br'))
    })
}

function add_carro_att() {
    container = document.getElementById('carros-att-cliente')
    row = criar_linha_carro('', { carro: '', placa: '', ano: '' })
    container.appendChild(row)
    container.appendChild(document.createElement('br'))
}

function salvar_cliente() {
    id_cliente = document.getElementById('cliente-select').value

    if (!id_cliente) {
        return
    }

    csrf_token = document.querySelector('input[name=csrfmiddlewaretoken]').value

    data = new FormData()
    data.append('id_cliente', id_cliente)
    data.append('nome', document.getElementById('nome').value)
    data.append('sobrenome', document.getElementById('sobrenome').value)
    data.append('email', document.getElementById('email').value)
    data.append('telefone', document.getElementById('telefone').value)
    data.append('cpf', document.getElementById('cpf').value)

    fetch("/clientes/editar-cliente/", {
        method: "POST",
        headers: {
            "X-CSRFToken": csrf_token,
        },
        body: data
    }).then(function (response) {
        return response.json()
    }).then(function (resp) {
        if (resp['erro']) {
            alert(resp['erro'])
        } else {
            alert('Cliente atualizado com sucesso!')
        }
    })
}

function excluir_cliente() {
    id_cliente = document.getElementById('cliente-select').value

    if (!id_cliente) {
        return
    }

    if (!confirm('Tem certeza que deseja excluir esse cliente? Os carros dele também serão apagados.')) {
        return
    }

    csrf_token = document.querySelector('input[name=csrfmiddlewaretoken]').value

    data = new FormData()
    data.append('id_cliente', id_cliente)

    fetch("/clientes/excluir-cliente/", {
        method: "POST",
        headers: {
            "X-CSRFToken": csrf_token,
        },
        body: data
    }).then(function (response) {
        return response.json()
    }).then(function () {
        location.reload()
    })
}

function salvar_carro(botao) {
    row = botao.closest('.row')
    id_cliente = document.getElementById('cliente-select').value

    if (!id_cliente) {
        return
    }

    csrf_token = document.querySelector('input[name=csrfmiddlewaretoken]').value

    data = new FormData()
    data.append('id_cliente', id_cliente)
    data.append('carro_id', row.dataset.carroId || '')
    data.append('carro', row.querySelector('[data-campo=carro]').value)
    data.append('placa', row.querySelector('[data-campo=placa]').value)
    data.append('ano', row.querySelector('[data-campo=ano]').value)

    fetch("/clientes/salvar-carro/", {
        method: "POST",
        headers: {
            "X-CSRFToken": csrf_token,
        },
        body: data
    }).then(function (response) {
        return response.json()
    }).then(function (resp) {
        if (resp['erro']) {
            alert(resp['erro'])
        } else {
            row.dataset.carroId = resp['carro_id']
            alert('Carro salvo com sucesso!')
        }
    })
}

function excluir_carro(botao) {
    row = botao.closest('.row')
    quebra_linha = row.nextElementSibling

    if (!row.dataset.carroId) {
        row.remove()
        if (quebra_linha) {
            quebra_linha.remove()
        }
        return
    }

    if (!confirm('Tem certeza que deseja excluir esse carro?')) {
        return
    }

    id_cliente = document.getElementById('cliente-select').value
    csrf_token = document.querySelector('input[name=csrfmiddlewaretoken]').value

    data = new FormData()
    data.append('id_cliente', id_cliente)
    data.append('carro_id', row.dataset.carroId)

    fetch("/clientes/excluir-carro/", {
        method: "POST",
        headers: {
            "X-CSRFToken": csrf_token,
        },
        body: data
    }).then(function (response) {
        return response.json()
    }).then(function () {
        row.remove()
        if (quebra_linha) {
            quebra_linha.remove()
        }
    })
}