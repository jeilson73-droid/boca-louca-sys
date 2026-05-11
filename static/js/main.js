// Variáveis do Carrinho
let carrinho = [];
let total = 0.0;

// Função para exibir/esconder a seleção de mesas no visual (NOVO)
function verificarSelecaoMesa() {
    const canal = document.getElementById('canal-venda').value;
    const selectMesa = document.getElementById('mesa-selecionada');
    
    if (canal === 'Salão') {
        selectMesa.style.display = 'block'; 
    } else {
        selectMesa.style.display = 'none'; 
        selectMesa.value = ''; 
    }
}

// Função chamada quando clica em um Lanche
function adicionarAoCarrinho(id, nome, preco) {
    carrinho.push({ id: id, nome: nome, preco: preco });
    total += preco;
    atualizarTelaCarrinho();
}

// Função para remover um item específico pelo índice
function removerDoCarrinho(index) {
    total -= carrinho[index].preco;
    carrinho.splice(index, 1);
    atualizarTelaCarrinho();
}

function atualizarTelaCarrinho() {
    const lista = document.getElementById('lista-carrinho');
    const displayTotal = document.getElementById('valor-total');
    
    lista.innerHTML = ''; 

    if (carrinho.length === 0) {
        lista.innerHTML = '<li class="vazio">Nenhum item adicionado...</li>';
    } else {
        carrinho.forEach((item, index) => {
            lista.innerHTML += `
                <li>
                    <span>${item.nome}</span>
                    <span class="item-preco-remocao">
                        R$ ${item.preco.toFixed(2)}
                        <button class="btn-remover" onclick="removerDoCarrinho(${index})" title="Remover item">
                            <i class="fas fa-trash"></i>
                        </button>
                    </span>
                </li>
            `;
        });
    }
    
    displayTotal.innerText = `R$ ${Math.abs(total).toFixed(2)}`;
}

// Comunica com o Python para finalizar a venda e dar baixa no estoque
function finalizarPedido() {
    if (carrinho.length === 0) {
        alert("O carrinho está vazio!");
        return;
    }

    const canalSelecionado = document.getElementById('canal-venda').value;
    const selectMesa = document.getElementById('mesa-selecionada');
    // Força mesaId a ser uma string vazia se não tiver selecionado nada, para a trava funcionar
    const mesaId = selectMesa ? selectMesa.value : ""; 
    
    // ==========================================
    // A TRAVA INQUEBRÁVEL DA MESA
    // ==========================================
    if (canalSelecionado === 'Salão' && mesaId === "") {
        alert("🚫 AÇÃO BLOQUEADA!\n\nVocê selecionou 'Consumo Local (Salão)'. É OBRIGATÓRIO selecionar em qual Mesa o cliente está sentado para enviar o pedido.");
        return; // Impede o sistema de continuar e fechar o pedido
    }

    let canalFinal = canalSelecionado;
    if (canalSelecionado === 'Salão') {
        const textoMesa = selectMesa.options[selectMesa.selectedIndex].text;
        canalFinal = `Salão - ${textoMesa.split(' - ')[0]}`; 
    }

    const idsProdutos = carrinho.map(item => item.id);

    fetch('/api/vender', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            produtos_ids: idsProdutos,
            canal: canalFinal,
            tipo: canalSelecionado === 'Salão' ? 'Salão' : 'Delivery',
            mesa_id: mesaId ? parseInt(mesaId) : null
        })
    })
    .then(async response => {
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.erro || "Erro na venda");
        }
        return data;
    })
    .then(data => {
        alert("✅ " + data.mensagem); 
        
        if (data.alertas && data.alertas.length > 0) {
            alert("⚠️ " + data.alertas.join("\n"));
        }

        carrinho = [];
        total = 0.0;
        atualizarTelaCarrinho();
        // Recarrega a página para esconder a caixa da mesa novamente
        window.location.reload(); 
    })
    .catch(error => {
        alert(error.message); 
    });
}

// Comunica com o Python para registrar um desperdício
function registrarPerda() {
    const insumoId = document.getElementById('insumo-perda').value;
    const qtd = document.getElementById('qtd-perda').value;
    const motivo = document.getElementById('motivo-perda').value;

    if (!qtd || !motivo) {
        alert("Preencha a quantidade e o motivo!");
        return;
    }

    fetch('/api/perda', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            insumo_id: insumoId,
            quantidade: parseFloat(qtd),
            motivo: motivo
        })
    })
    .then(response => response.json())
    .then(data => {
        alert("Desperdício registrado e estoque atualizado!");
        window.location.reload(); 
    })
    .catch(error => console.error('Erro:', error));
}

// Comunica com o Python para ajustar o estoque manualmente
function ajustarEstoque(id, nome) {
    const novaQuantidade = prompt(`Digite a NOVA QUANTIDADE REAL (total) para: ${nome}`);

    if (novaQuantidade === null || novaQuantidade.trim() === "") {
        return; 
    }

    const qtdFloat = parseFloat(novaQuantidade);
    
    if (isNaN(qtdFloat) || qtdFloat < 0) {
        alert("Por favor, digite um número válido.");
        return;
    }

    fetch('/api/ajustar_estoque', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            insumo_id: id,
            nova_quantidade: qtdFloat
        })
    })
    .then(response => response.json())
    .then(data => {
        alert(data.mensagem);
        window.location.reload(); 
    })
    .catch(error => console.error('Erro:', error));
}
