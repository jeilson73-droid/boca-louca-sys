// Variáveis do Carrinho
let carrinho = [];
let valorTotal = 0.0;

// Função chamada quando você clica em um lanche no PDV
function adicionarAoCarrinho(id, nome, preco) {
    carrinho.push({ id: id, nome: nome, preco: preco });
    valorTotal += preco;
    atualizarTelaCarrinho();
}

// Função para atualizar a lista e o valor na tela do Caixa
function atualizarTelaCarrinho() {
    const lista = document.getElementById('lista-carrinho');
    const totalInput = document.getElementById('total-pedido');
    
    // Se não estiver na tela do PDV, ignora
    if (!lista) return;

    lista.innerHTML = '';

    if (carrinho.length === 0) {
        lista.innerHTML = '<p style="color: #888; font-size: 14px;">Nenhum item adicionado...</p>';
        if (totalInput) totalInput.innerText = 'R$ 0.00';
        return;
    }

    carrinho.forEach((item, index) => {
        lista.innerHTML += `
            <div style="display: flex; justify-content: space-between; margin-bottom: 10px; padding-bottom: 5px; border-bottom: 1px dashed #ccc;">
                <span>${item.nome}</span>
                <span>
                    <strong style="color: #28a745;">R$ ${item.preco.toFixed(2)}</strong>
                    <button onclick="removerDoCarrinho(${index}, ${item.preco})" style="background: transparent; border: none; color: #E61A1A; cursor: pointer; font-weight: bold; margin-left: 10px;">X</button>
                </span>
            </div>
        `;
    });

    if (totalInput) {
        totalInput.innerText = `R$ ${valorTotal.toFixed(2)}`;
    }
}

// Função para remover um item se o caixa clicou errado
function removerDoCarrinho(index, preco) {
    carrinho.splice(index, 1);
    valorTotal -= preco;
    atualizarTelaCarrinho();
}

// Função acionada ao clicar em "FINALIZAR PEDIDO"
function finalizarPedido() {
    if (carrinho.length === 0) {
        alert("O carrinho está vazio! Adicione algum lanche.");
        return;
    }

    // Pega o tipo de pedido (Balcão, Delivery, Salão)
    const selectTipo = document.getElementById('tipo-pedido');
    const tipo = selectTipo ? selectTipo.value : 'Balcão / Retirada';

    // Pega a mesa (se existir na tela)
    const selectMesa = document.getElementById('mesa-id');
    // CORREÇÃO 1: Força o número da mesa a ser um Inteiro (parseInt)
    const mesaId = selectMesa && selectMesa.value ? parseInt(selectMesa.value) : null;

    // Extrai apenas os IDs dos produtos para o Python processar
    const produtosIds = carrinho.map(item => item.id);

    // Envia os dados para a nossa rota do routes.py
    fetch('/api/vender', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            produtos_ids: produtosIds,
            tipo: tipo,
            canal: 'Caixa', // Identifica que o pedido veio do admin
            mesa_id: mesaId
        })
    })
    .then(async response => {
        // CORREÇÃO 2: ESCUDO ANTI-ERRO
        // Verifica se o servidor respondeu com os dados certos ou se o Python "crashou"
        const contentType = response.headers.get("content-type");
        if (!contentType || !contentType.includes("application/json")) {
            throw new Error("🚨 O servidor Python sofreu um travamento! Vá no VS Code e olhe as últimas linhas do Terminal (a telinha preta) para vermos qual foi o erro exato.");
        }
        
        const data = await response.json();
        // Se o Python mandou um aviso de erro proposital (ex: falta de estoque), nós disparamos aqui
        if (!response.ok) { throw new Error(data.erro || "Erro ao processar pedido."); }
        return data;
    })
    .then(data => {
        alert("✅ Pedido finalizado e enviado para a cozinha!");
        
        // Avisos de estoque baixo (se o Python mandar)
        if (data.alertas && data.alertas.length > 0) {
            alert(data.alertas.join("\n"));
        }

        // Limpa o carrinho para o próximo cliente
        carrinho = [];
        valorTotal = 0.0;
        atualizarTelaCarrinho();
    })
    .catch(erro => {
        console.error('Erro na venda:', erro);
        // Agora o alerta mostra exatamente o que deu errado!
        alert(erro.message); 
    });
}