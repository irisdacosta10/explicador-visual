// ========== CONFIGURACAO ==========

const API_URL = 'http://localhost:5000';
let usuarioAutenticado = null;
let tokenJWT = null;
let isGenerating = false;

// ========== AUTENTICACAO ==========

async function registrar() {
  const email = prompt('Email:');
  if (!email) {
    alert('Por favor, insira um email válido.');
    return;
  }
  
  const senha = prompt('Senha:');
  if (!senha) {
    alert('Por favor, insira uma senha (mínimo 4 caracteres).');
    return;
  }
  
  const nome = prompt('Seu nome:');
  if (!nome) {
    alert('Por favor, insira o seu nome (mínimo 2 caracteres).');
    return;
  }
  
  try {
    const resp = await fetch(`${API_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, senha, nome })
    });
    
    const data = await resp.json();
    
    if (resp.ok) {
      alert('✓ Registro realizado com sucesso!\nAgora faça login com as suas credenciais.');
    } else {
      alert('✗ Erro no registro:\n' + (data.mensagem || data.erro || 'Erro desconhecido'));
    }
  } catch (err) {
    alert('✗ Erro ao registrar:\n' + err.message);
  }
}

async function login() {
  const email = prompt('Email:');
  if (!email) {
    alert('Por favor, insira o seu email.');
    return;
  }
  
  const senha = prompt('Senha:');
  if (!senha) {
    alert('Por favor, insira a sua senha.');
    return;
  }
  
  try {
    const resp = await fetch(`${API_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, senha })
    });
    
    const data = await resp.json();
    
    if (resp.ok) {
      tokenJWT = data.token;
      usuarioAutenticado = data.usuario;
      
      localStorage.setItem('tokenJWT', tokenJWT);
      localStorage.setItem('usuario', JSON.stringify(usuarioAutenticado));
      
      document.getElementById('statusUser').innerHTML = 
        `Conectado como: <strong>${usuarioAutenticado.nome}</strong> (${usuarioAutenticado.email})`;
      
      document.getElementById('botoesAuth').style.display = 'none';
      document.getElementById('botoesApp').style.display = 'flex';
      
      alert('✓ Login realizado com sucesso!');
      console.log('[AUTH] Token JWT obtido');
      
    } else {
      alert('✗ Erro no login:\n' + (data.mensagem || data.erro || 'Email ou senha incorretos'));
    }
  } catch (err) {
    alert('✗ Erro ao fazer login:\n' + err.message);
  }
}

function logout() {
  tokenJWT = null;
  usuarioAutenticado = null;
  localStorage.removeItem('tokenJWT');
  localStorage.removeItem('usuario');
  
  document.getElementById('statusUser').innerHTML = 'Nao autenticado';
  document.getElementById('botoesAuth').style.display = 'flex';
  document.getElementById('botoesApp').style.display = 'none';
  
  alert('Logout realizado com sucesso!');
}

// ========== GERACAO DE EXPLICACOES ==========

async function explicar() {
  if (!tokenJWT) {
    alert('Faca login primeiro!');
    return;
  }
  
  const pergunta = document.getElementById('inputQuestao').value.trim();
  const textoEl = document.getElementById('explanacao-texto');
  const videoEl = document.getElementById('videoArea');

  if (!pergunta) {
    alert('Escreva uma pergunta');
    return;
  }

  if (isGenerating) {
    alert('Uma explicação já está sendo gerada. Aguarde...');
    return;
  }

  isGenerating = true;
  console.log('[DEBUG] isGenerating = true');
  textoEl.textContent = 'A gerar explicação...';
  videoEl.innerHTML = '';

  try {
    const resp = await fetch(`${API_URL}/api/explicar`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${tokenJWT}`
      },
      body: JSON.stringify({ pergunta })
    });

    const data = await resp.json();

    if (!resp.ok) {
      textoEl.textContent = 'Erro: ' + (data.erro || 'Nao foi possivel gerar a explicacao');
      isGenerating = false;
      console.log('[DEBUG] isGenerating = false (erro)');
      return;
    }

    console.log('[DEBUG] Dados recebidos com sucesso');
    
    // Exibir texto
    textoEl.textContent = data.texto || 'Explicação gerada.';

    // Montar video ou slideshow com audio
    videoEl.innerHTML = '';
    
    // ===== PRIORIDADE 1: Video (novo sistema) =====
    if (data.video) {
      console.log('[DEBUG] Video detectado');
      
      const videoElement = document.createElement('video');
      videoElement.id = 'expVideo';
      videoElement.src = 'data:video/mp4;base64,' + data.video;
      videoElement.controls = true;
      videoElement.style.maxWidth = '100%';
      videoElement.style.height = 'auto';
      videoElement.style.borderRadius = '12px';
      videoElement.style.boxShadow = '0 4px 20px rgba(0,0,0,0.2)';
      videoElement.style.display = 'block';
      
      videoEl.appendChild(videoElement);
      
      const Play = () => {
        console.log('[DEBUG] Video iniciado');
        videoElement.play().catch(err => {
          console.error('[DEBUG] Erro ao fazer play do video:', err);
        });
      };
      
      const finalizarRequisicao = () => {
        console.log('[DEBUG] Video terminou, liberando isGenerating');
        isGenerating = false;
      };
      
      videoElement.onended = finalizarRequisicao;
      videoElement.onerror = () => {
        console.warn('[DEBUG] Erro ao reproduzir video');
        isGenerating = false;
      };
      
      // Auto-play
      setTimeout(Play, 500);
    }
    // ===== PRIORIDADE 2: Audio + Imagem/SVG (sistema antigo) =====
    else if (data.audio) {
      console.log('[DEBUG] Audio detectado (fallback)');
      
      const container = document.createElement('div');
      container.style.position = 'relative';
      container.style.width = '100%';
      container.style.maxWidth = '900px';
      container.style.height = '500px';
      container.style.margin = '20px auto';
      container.style.overflow = 'hidden';
      container.style.borderRadius = '12px';
      container.style.boxShadow = '0 4px 20px rgba(0,0,0,0.2)';
      container.style.backgroundColor = '#f0f0f0';
      container.style.display = 'flex';
      container.style.alignItems = 'center';
      container.style.justifyContent = 'center';
      container.style.flexDirection = 'column';

      // Exibir imagem se disponivel
      if (data.imagem) {
        console.log('[DEBUG] Imagem detectada (Pexels)');
        const img = document.createElement('img');
        img.src = data.imagem;
        img.style.width = '100%';
        img.style.height = '100%';
        img.style.objectFit = 'cover';
        img.style.transition = 'opacity 0.5s ease-in-out';
        container.appendChild(img);
      }
      
      // Exibir animacao SVG se disponivel
      if (data.animacao) {
        console.log('[DEBUG] Animacao SVG detectada');
        const animImg = document.createElement('img');
        animImg.src = data.animacao;
        animImg.style.width = '100%';
        animImg.style.height = '100%';
        animImg.style.objectFit = 'contain';
        animImg.style.position = 'absolute';
        animImg.style.top = '0';
        animImg.style.left = '0';
        animImg.style.backgroundColor = 'rgba(255,255,255,0.9)';
        container.appendChild(animImg);
      }
      
      // Se nao tiver imagem nem animacao, mostrar placeholder
      if (!data.imagem && !data.animacao) {
        const placeholder = document.createElement('div');
        placeholder.style.width = '100%';
        placeholder.style.height = '100%';
        placeholder.style.backgroundColor = '#3498db';
        placeholder.style.display = 'flex';
        placeholder.style.alignItems = 'center';
        placeholder.style.justifyContent = 'center';
        placeholder.style.color = 'white';
        placeholder.style.fontSize = '24px';
        placeholder.style.fontWeight = 'bold';
        placeholder.textContent = 'Reproduzindo audio...';
        container.appendChild(placeholder);
      }

      videoEl.appendChild(container);

      // Reproduzir audio
      const audioEl = document.getElementById('narracao');
      audioEl.src = 'data:audio/mp3;base64,' + data.audio;
      
      const finalizarRequisicao = () => {
        console.log('[DEBUG] Audio terminou, liberando isGenerating');
        isGenerating = false;
      };
      
      audioEl.onended = finalizarRequisicao;
      audioEl.onerror = () => {
        console.warn('[DEBUG] Erro ao reproduzir audio');
        isGenerating = false;
      };
      
      audioEl.play().catch(err => {
        console.error('[DEBUG] Erro ao dar play:', err);
        isGenerating = false;
      });

    } else {
      console.log('[DEBUG] Sem video nem audio, liberando imediatamente');
      isGenerating = false;
    }

  } catch (err) {
    console.error('[DEBUG] Erro no fetch:', err);
    textoEl.textContent = 'Ocorreu um erro: ' + err.message;
    isGenerating = false;
  }
}

// ========== HISTORICO DE ATIVIDADES ==========

async function verHistorico() {
  if (!tokenJWT) {
    alert('Faca login primeiro!');
    return;
  }

  try {
    const resp = await fetch(`${API_URL}/api/historico`, {
      headers: {
        'Authorization': `Bearer ${tokenJWT}`
      }
    });

    const data = await resp.json();

    if (!resp.ok) {
      alert('Erro ao buscar historico: ' + data.erro);
      return;
    }

    let conteudo = `<h3>Seu Historico (${data.total} atividades)</h3>`;
    conteudo += '<table style="width:100%; border-collapse: collapse;">';
    conteudo += '<tr style="background:#f0f0f0;"><th style="border:1px solid #ccc;padding:8px;">Data</th><th style="border:1px solid #ccc;padding:8px;">Acao</th><th style="border:1px solid #ccc;padding:8px;">Detalhes</th></tr>';

    for (const log of data.atividades) {
      const data_str = new Date(log.timestamp).toLocaleString('pt-BR');
      const detalhes = log.detalhes.pergunta ? `Pergunta: "${log.detalhes.pergunta}"` : JSON.stringify(log.detalhes);
      
      conteudo += `<tr><td style="border:1px solid #ccc;padding:8px;">${data_str}</td><td style="border:1px solid #ccc;padding:8px;">${log.acao}</td><td style="border:1px solid #ccc;padding:8px;">${detalhes}</td></tr>`;
    }

    conteudo += '</table>';

    const modal = document.createElement('div');
    modal.style.position = 'fixed';
    modal.style.top = '0';
    modal.style.left = '0';
    modal.style.width = '100%';
    modal.style.height = '100%';
    modal.style.backgroundColor = 'rgba(0,0,0,0.7)';
    modal.style.display = 'flex';
    modal.style.alignItems = 'center';
    modal.style.justifyContent = 'center';
    modal.style.zIndex = '1000';

    const conteudoModal = document.createElement('div');
    conteudoModal.style.backgroundColor = 'white';
    conteudoModal.style.padding = '30px';
    conteudoModal.style.borderRadius = '10px';
    conteudoModal.style.maxWidth = '800px';
    conteudoModal.style.maxHeight = '80vh';
    conteudoModal.style.overflowY = 'auto';
    conteudoModal.innerHTML = conteudo + '<br><button onclick="this.closest(\'div\').parentElement.remove()" style="margin-top:20px;padding:10px 20px;background:#3498db;color:white;border:none;border-radius:5px;cursor:pointer;">Fechar</button>';

    modal.appendChild(conteudoModal);
    document.body.appendChild(modal);

  } catch (err) {
    alert('Erro: ' + err.message);
  }
}

// ========== INICIALIZACAO ==========

window.addEventListener('load', () => {
  // Verificar se ha token salvo
  const tokenSalvo = localStorage.getItem('tokenJWT');
  if (tokenSalvo) {
    tokenJWT = tokenSalvo;
    const usuarioSalvo = localStorage.getItem('usuario');
    if (usuarioSalvo) {
      usuarioAutenticado = JSON.parse(usuarioSalvo);
      document.getElementById('statusUser').innerHTML = 
        `Conectado como: <strong>${usuarioAutenticado.nome}</strong> (${usuarioAutenticado.email})`;
      document.getElementById('botoesAuth').style.display = 'none';
      document.getElementById('botoesApp').style.display = 'flex';
    }
  }
  
  console.log('[INIT] Frontend iniciado e pronto para uso');
});
