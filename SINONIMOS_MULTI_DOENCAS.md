# 📝 Dicionário Completo de Sinônimos: TB, Pneumonia e Asma

## 🎯 Objetivo
Mapear todas as variações linguísticas que médicos podem usar ao descrever sintomas e exames das 3 doenças.

---

## 🦠 TUBERCULOSE (já implementado)

### Sintomas
```python
TB_SYMPTOMS = {
    'tosse_cronica': {
        'synonyms': [
            'tosse', 'tossindo', 'tussis', 'tosse seca', 'tosse produtiva',
            'tosse há 3 semanas', 'tosse há 1 mês', 'tosse há 2 meses',
            'tosse persistente', 'tosse que não passa', 'tosse crônica'
        ]
    },
    'febre': {
        'synonyms': [
            'febre', 'febril', 'temperatura', 'hipertermia', 'febricitante',
            'febre vespertina', 'febre à tarde', 'febre à noite',
            'febre baixa', 'subfebril'
        ]
    },
    'perda_peso': {
        'synonyms': [
            'emagrecimento', 'perda de peso', 'perda peso', 'emagreceu',
            'perdeu peso', 'emagrecer', 'peso diminuiu', 'ficou magro',
            'emagreceu 5kg', 'perdeu 10kg'
        ]
    },
    'sudorese_noturna': {
        'synonyms': [
            'sudorese', 'suor noturno', 'suor à noite', 'transpira muito',
            'sudorese noturna', 'suor', 'suando', 'transpirando',
            'encharca o travesseiro', 'acorda suado', 'suor profuso'
        ]
    }
}
```

### Exames
```python
TB_EXAMS = {
    'raio_x_torax': {
        'synonyms': [
            'raio-x', 'raio x', 'rx', 'rx de tórax', 'radiografia',
            'radiografia de tórax', 'chapa do pulmão'
        ]
    },
    'baciloscopia': {
        'synonyms': [
            'baciloscopia', 'baar', 'pesquisa de baar',
            'baciloscopia de escarro', 'escarro baar'
        ]
    },
    'cultura_escarro': {
        'synonyms': [
            'cultura', 'cultura de escarro', 'cultura para bk',
            'cultura para tuberculose', 'cultura micobactéria'
        ]
    },
    'igra': {
        'synonyms': [
            'igra', 'quantiferon', 'quantiferon-tb', 'teste igra',
            'interferon gamma'
        ]
    },
    'ppd': {
        'synonyms': [
            'ppd', 'prova tuberculínica', 'teste tuberculínico',
            'derivado proteico purificado', 'mantoux'
        ]
    }
}
```

---

## 🫁 PNEUMONIA (a implementar)

### Sintomas
```python
PNEUMONIA_SYMPTOMS = {
    'febre_alta': {
        'name': 'Febre alta (≥38°C)',
        'synonyms': [
            'febre alta', 'febre acima de 38', 'febre 39', 'febre 40',
            'febril', 'febre elevada', 'temperatura alta', 'hipertermia',
            'febrão', 'febre intensa'
        ],
        'regex_patterns': [
            r'febre\s+(?:de\s+)?(\d+)(?:°|graus)',  # "febre de 39°"
            r'temperatura\s+(?:de\s+)?(\d+)',         # "temperatura 38.5"
        ],
        'threshold': 38.0  # ≥38°C
    },
    
    'tosse_produtiva': {
        'name': 'Tosse produtiva (com catarro)',
        'synonyms': [
            'tosse produtiva', 'tosse com catarro', 'tosse com expectoração',
            'tosse com secreção', 'catarro', 'escarro', 'expectoração',
            'tosse úmida', 'tosse com fleuma', 'tossindo catarro',
            'catarro amarelo', 'catarro verde', 'catarro purulento',
            'escarro purulento', 'secreção amarelada', 'catarro espesso'
        ],
        'colors': [
            'amarelo', 'amarelado', 'verde', 'esverdeado', 'purulento',
            'amarelo-esverdeado', 'esverdinhado'
        ]
    },
    
    'dor_toracica': {
        'name': 'Dor torácica',
        'synonyms': [
            'dor torácica', 'dor no peito', 'dor toracica', 'dor ao respirar',
            'dor pleurítica', 'dor ao inspirar', 'aperto no peito',
            'pontada no peito', 'fisgada no peito', 'dor ao tossir',
            'dor no tórax', 'dor lateral do peito'
        ]
    },
    
    'dispneia': {
        'name': 'Falta de ar (dispneia)',
        'synonyms': [
            'dispneia', 'falta de ar', 'dispneia aos esforços',
            'cansaço', 'canseira', 'fôlego curto', 'dificuldade para respirar',
            'respiração difícil', 'fica sem ar', 'ofegante',
            'ar curto', 'respiração curta'
        ]
    },
    
    'mal_estar': {
        'name': 'Mal-estar geral',
        'synonyms': [
            'mal-estar', 'mal estar', 'indisposição', 'prostração',
            'fraqueza', 'abatido', 'derrubado', 'mole', 'sem energia',
            'cansado', 'fadiga', 'astenia', 'indisposto'
        ]
    }
}
```

### Exames
```python
PNEUMONIA_EXAMS = {
    'raio_x_torax': {
        'name': 'Raio-X de tórax',
        'synonyms': [
            'raio-x', 'raio x', 'rx', 'rx tórax', 'radiografia',
            'radiografia de tórax', 'chapa'
        ],
        'findings': {
            'consolidacao': [
                'consolidação', 'consolidacao', 'consolidação alveolar',
                'opacidade', 'opacificação', 'área de consolidação'
            ],
            'infiltrado_lobar': [
                'infiltrado lobar', 'infiltrado', 'infiltração',
                'infiltrado no lobo', 'comprometimento lobar'
            ],
            'broncograma': [
                'broncograma aéreo', 'broncograma', 'broncograma aereo'
            ],
            'derrame': [
                'derrame pleural', 'derrame', 'efusão pleural',
                'líquido pleural', 'liquido na pleura'
            ]
        }
    },
    
    'tomografia_torax': {
        'name': 'Tomografia de tórax',
        'synonyms': [
            'tomografia', 'tc', 'tc de tórax', 'tc torax',
            'tomografia computadorizada', 'tomo'
        ]
    },
    
    'hemograma': {
        'name': 'Hemograma',
        'synonyms': [
            'hemograma', 'hemograma completo', 'hemo', 'exame de sangue'
        ],
        'findings': {
            'leucocitose': [
                'leucocitose', 'leucócitos elevados', 'leucócitos altos',
                'leucócitos aumentados', 'glóbulos brancos elevados',
                'gb elevado', 'leuco alto'
            ],
            'desvio_esquerda': [
                'desvio à esquerda', 'desvio esquerda', 'desvio',
                'bastonetes elevados', 'bastões elevados',
                'neutrofilia com desvio', 'neutrofilia'
            ]
        },
        'values': {
            'leucocitose_threshold': 10000  # >10.000/mm³
        }
    },
    
    'pcr': {
        'name': 'PCR (Proteína C Reativa)',
        'synonyms': [
            'pcr', 'proteína c reativa', 'proteina c reativa',
            'pcr elevado', 'pcr alto', 'pcr aumentado'
        ],
        'threshold': 10.0  # >10 mg/L geralmente
    },
    
    'procalcitonina': {
        'name': 'Procalcitonina',
        'synonyms': [
            'procalcitonina', 'pct', 'procalcitonina elevada',
            'procalcitonina alta', 'procalcitonina aumentada'
        ],
        'threshold': 0.5  # >0.5 ng/mL
    },
    
    'cultura_escarro': {
        'name': 'Cultura de escarro',
        'synonyms': [
            'cultura', 'cultura de escarro', 'cultura escarro',
            'escarro cultura', 'bacterioscopia'
        ],
        'agents': [
            'streptococcus pneumoniae', 'pneumococo', 's. pneumoniae',
            'haemophilus influenzae', 'h. influenzae',
            'staphylococcus', 'klebsiella', 'pseudomonas'
        ]
    },
    
    'pcr_molecular': {
        'name': 'PCR molecular',
        'synonyms': [
            'pcr molecular', 'teste molecular', 'pcr para bactéria',
            'painel respiratório', 'pcr multiplex'
        ]
    }
}
```

---

## 🫁 ASMA (a implementar)

### Sintomas
```python
ASMA_SYMPTOMS = {
    'dispneia_recorrente': {
        'name': 'Episódios recorrentes de falta de ar',
        'synonyms': [
            'dispneia', 'falta de ar', 'dispneia recorrente',
            'crises de falta de ar', 'episódios de dispneia',
            'falta de ar às vezes', 'fôlego curto', 'fica sem ar',
            'crise asmática', 'crise de asma', 'falta de ar repetida'
        ]
    },
    
    'chiado': {
        'name': 'Chiado no peito (sibilos)',
        'synonyms': [
            'chiado', 'chiado no peito', 'sibilância', 'sibilos',
            'sibilo', 'piado', 'chia ao respirar', 'peito chiando',
            'apito no peito', 'miado', 'ronco no peito',
            'chiado ao expirar', 'som de apito'
        ],
        'note': 'MUITO ESPECÍFICO DE ASMA - alta especificidade'
    },
    
    'tosse_seca': {
        'name': 'Tosse seca',
        'synonyms': [
            'tosse seca', 'tosse sem catarro', 'tosse improdutiva',
            'tosse irritativa', 'tosse noturna', 'tosse pela manhã',
            'tosse ao dormir', 'tosse que acorda', 'tosse de madrugada',
            'tosse à noite', 'tosse matinal'
        ],
        'timing': [
            'noturna', 'à noite', 'de noite', 'madrugada',
            'matinal', 'pela manhã', 'ao acordar'
        ]
    },
    
    'desencadeantes': {
        'name': 'Desencadeantes identificados',
        'categories': {
            'exercicio': [
                'após exercício', 'ao correr', 'ao fazer esporte',
                'educação física', 'atividade física', 'esforço',
                'ao subir escada', 'exercício', 'corrida'
            ],
            'alergenos': [
                'poeira', 'pó', 'ácaro', 'mofo', 'umidade',
                'pelo de animal', 'cachorro', 'gato', 'perfume',
                'cheiro forte', 'produtos de limpeza', 'tinta',
                'pólen', 'flores', 'grama', 'árvores'
            ],
            'irritantes': [
                'fumaça', 'cigarro', 'cheiro de cigarro',
                'poluição', 'ar poluído', 'gases', 'vapores'
            ],
            'clima': [
                'frio', 'tempo frio', 'ar frio', 'mudança de temperatura',
                'ar condicionado', 'vento', 'tempo seco', 'umidade'
            ],
            'emocional': [
                'estresse', 'nervoso', 'ansiedade', 'riso',
                'emoção forte', 'choro'
            ]
        }
    }
}
```

### Exames
```python
ASMA_EXAMS = {
    'espirometria': {
        'name': 'Espirometria',
        'synonyms': [
            'espirometria', 'prova de função pulmonar',
            'teste de sopro', 'exame do pulmão', 'teste pulmonar'
        ],
        'parameters': {
            'vef1': {
                'synonyms': [
                    'vef1', 'vef 1', 'volume expiratório forçado',
                    'fev1', 'vef1 reduzido', 'vef1 baixo'
                ],
                'threshold': 80  # <80% do previsto
            },
            'reversibilidade': {
                'synonyms': [
                    'reversibilidade', 'broncodilatador', 'bd',
                    'após bd', 'pós-bd', 'resposta ao bd',
                    'melhora com bd', 'reversível'
                ],
                'threshold': 12  # ≥12% de melhora
            },
            'cvf': {
                'synonyms': [
                    'cvf', 'capacidade vital forçada', 'fvc'
                ]
            },
            'relacao': {
                'synonyms': [
                    'vef1/cvf', 'relação vef1/cvf', 'índice de tiffeneau'
                ],
                'threshold': 0.7  # <0.7 sugere obstrução
            }
        }
    },
    
    'broncoprovocacao': {
        'name': 'Teste de broncoprovocação',
        'synonyms': [
            'broncoprovocação', 'teste de metacolina',
            'teste de exercício', 'provocação brônquica',
            'teste de hiperresponsividade'
        ],
        'types': {
            'metacolina': [
                'metacolina', 'teste de metacolina',
                'provocação com metacolina'
            ],
            'exercicio': [
                'exercício', 'teste de exercício',
                'provocação com exercício', 'teste de esforço'
            ]
        }
    },
    
    'feno': {
        'name': 'FeNO (Óxido Nítrico Exalado)',
        'synonyms': [
            'feno', 'óxido nítrico', 'oxido nitrico exalado',
            'no exalado', 'feno elevado', 'feno alto'
        ],
        'thresholds': {
            'baixo': 25,      # <25 ppb
            'intermediario': 35,  # 25-50 ppb
            'alto': 50        # >50 ppb
        },
        'significance': '>35 ppb sugere inflamação eosinofílica'
    },
    
    'raio_x_torax': {
        'name': 'Raio-X de tórax',
        'synonyms': [
            'raio-x', 'raio x', 'rx', 'rx tórax', 'radiografia'
        ],
        'expected': 'normal',  # Na asma, geralmente é normal
        'findings': {
            'normal': ['normal', 'sem alterações', 'sem anormalidades'],
            'hiperinsuflacao': ['hiperinsuflação', 'hiperinsuflacao']
        }
    },
    
    'resposta_terapeutica': {
        'name': 'Resposta terapêutica',
        'categories': {
            'broncodilatador': {
                'synonyms': [
                    'broncodilatador', 'bd', 'beta2', 'salbutamol',
                    'fenoterol', 'bombinha', 'aerolin', 'berotec',
                    'melhora com bd', 'respondeu ao bd'
                ],
                'response': [
                    'melhorou', 'melhora', 'aliviou', 'passou',
                    'sintomas cessaram', 'ficou melhor', 'alívio',
                    'resposta positiva', 'respondeu bem'
                ]
            },
            'corticoide': {
                'synonyms': [
                    'corticoide', 'corticosteroide', 'corticoide inalatório',
                    'budesonida', 'fluticasona', 'beclometasona',
                    'clenil', 'alenia', 'symbicort'
                ],
                'response': [
                    'controlou', 'estabilizou', 'sem crises',
                    'melhorou muito', 'sintomas controlados'
                ]
            }
        }
    }
}
```

---

## 🔬 Padrões Regex Úteis

```python
# Para capturar valores numéricos em exames
REGEX_PATTERNS = {
    'temperatura': r'(?:febre|temperatura).*?(\d+(?:[.,]\d+)?)(?:°|graus)?',
    'leucocitos': r'leuc[oó]citos.*?(\d+(?:\.\d+)?)',
    'pcr': r'pcr.*?(\d+(?:[.,]\d+)?)',
    'vef1': r'vef\s*1.*?(\d+)%?',
    'reversibilidade': r'revers.*?(\d+)%',
    'feno': r'feno.*?(\d+)\s*ppb',
    'duracao_tosse': r'tosse.*?(\d+)\s*(semanas?|meses?)',
    'perda_peso': r'(?:perdeu|emagreceu|perda.*?peso).*?(\d+)\s*kg',
}
```

---

## 📊 Matriz de Sinônimos por Categoria

### **Sintomas Comuns**
```python
COMMON_SYMPTOMS = {
    'presente': ['sim', 'positivo', 'tem', 'apresenta', 'relata', 'refere'],
    'ausente': ['não', 'negativo', 'não tem', 'ausente', 'nega'],
    'intensidade': {
        'leve': ['leve', 'pouco', 'discreto', 'mínimo'],
        'moderado': ['moderado', 'médio', 'regular'],
        'intenso': ['intenso', 'grave', 'severo', 'forte', 'muito']
    },
    'frequencia': {
        'raro': ['raro', 'às vezes', 'ocasional'],
        'frequente': ['frequente', 'sempre', 'diário', 'todo dia'],
        'constante': ['constante', 'contínuo', 'o tempo todo']
    }
}
```

### **Achados de Exames**
```python
EXAM_RESULTS = {
    'positivo': [
        'positivo', '+', 'pos', 'reagente', 'detectado',
        'presente', 'identificado', 'cresceu', 'isolado'
    ],
    'negativo': [
        'negativo', '-', 'neg', 'não reagente', 'não detectado',
        'ausente', 'não identificado', 'não cresceu'
    ],
    'alterado': [
        'alterado', 'anormal', 'patológico', 'sugestivo',
        'compatível', 'suspeito'
    ],
    'normal': [
        'normal', 'sem alterações', 'sem anormalidades',
        'dentro da normalidade', 'wn', 'wnl'
    ],
    'inconclusivo': [
        'inconclusivo', 'duvidoso', 'indeterminado',
        'não conclusivo', 'aguardando'
    ]
}
```

---

## 💡 Dicas de Implementação

### **1. Prioridade de Matching**
Quando múltiplos sinônimos podem ser aplicados:
```python
# Ordem de prioridade
1. Termos mais específicos primeiro (ex: "tosse produtiva" antes de "tosse")
2. Frases completas antes de palavras isoladas
3. Termos técnicos antes de coloquiais
```

### **2. Normalização de Texto**
```python
def normalizar_texto(texto):
    """
    Preparar texto para matching
    """
    texto = texto.lower()
    texto = unidecode(texto)  # Remove acentos
    texto = re.sub(r'\s+', ' ', texto)  # Normaliza espaços
    return texto.strip()
```

### **3. Matching Fuzzy para Typos**
```python
from difflib import SequenceMatcher

def fuzzy_match(termo, sinonimo, threshold=0.85):
    """
    Permite pequenos erros de digitação
    """
    ratio = SequenceMatcher(None, termo, sinonimo).ratio()
    return ratio >= threshold
```

### **4. Context-Aware Extraction**
```python
# Exemplo: "sem febre" vs "febre alta"
def extract_with_negation(texto, sintoma, sinonimos):
    """
    Detecta negação antes do sintoma
    """
    negations = ['sem', 'não', 'nega', 'ausente', 'sem relato']
    
    for sin in sinonimos:
        if sin in texto:
            # Verificar se há negação antes
            idx = texto.find(sin)
            before = texto[max(0, idx-20):idx]
            
            if any(neg in before for neg in negations):
                return {'present': False, 'explicitly_denied': True}
            else:
                return {'present': True}
    
    return {'present': False, 'explicitly_denied': False}
```

---

## ✅ Checklist de Validação de Sinônimos

Para cada sintoma/exame, verificar:

- [ ] Inclui termos técnicos corretos
- [ ] Inclui variações coloquiais
- [ ] Inclui abreviações comuns
- [ ] Considera erros de digitação comuns
- [ ] Remove acentuação quando necessário
- [ ] Testa negações ("sem febre", "não tem chiado")
- [ ] Captura valores numéricos quando aplicável
- [ ] Diferencia intensidades (leve, moderado, grave)

---

**Este dicionário será a base para a implementação do Entity Extractor multi-doenças!** 📚
