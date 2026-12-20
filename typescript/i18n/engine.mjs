/** Localized presentations of canonical engine diagnostics. The engine text is unchanged and remains visible after the translation. */
const rows = {};
function row(en, es, de, fr, pt, it, zh, ja) {
  rows[en] = {
    es,
    de,
    fr,
    pt,
    it,
    zh,
    ja
  };
}
row('Acceptance', 'Criterio de aceptación', 'Akzeptanz', 'Critère d’acceptation', 'Critério de aceitação', 'Criterio di accettazione', '接受条件', '受理条件');
row('Aggregate input size exceeds 16 MiB', 'El tamaño agregado supera 16 MiB', 'Die Gesamtgröße überschreitet 16 MiB', 'La taille cumulée dépasse 16 MiB', 'O tamanho agregado excede 16 MiB', 'La dimensione complessiva supera 16 MiB', '输入合计超过 16 MiB', '入力の合計が 16 MiB を超えています');
row('Anchor schema', 'Esquema de ancla', 'Ankerschema', 'Schéma d’ancre', 'Esquema da âncora', 'Schema dell’ancora', '锚的模式不符', 'アンカーのスキーマ');
row('Approval schema', 'Esquema de aprobación', 'Genehmigungsschema', 'Schéma d’approbation', 'Esquema de aprovação', 'Schema di approvazione', '批准模式不符', '承認のスキーマ');
row('Bad Adler-32', 'Adler-32 incorrecto', 'Ungültige Adler-32-Prüfsumme', 'Adler-32 incorrect', 'Adler-32 incorreto', 'Adler-32 non valido', 'Adler-32 校验错误', 'Adler-32 が不正です');
row('Branch weight limit', 'Límite de pesos de ramificación', 'Grenze für Verzweigungsgewichte', 'Limite de poids de branchement', 'Limite de pesos de ramificação', 'Limite dei pesi di diramazione', '分支权重上限', '分岐の重み上限');
row('Branch work limit', 'Límite de trabajo de ramificación', 'Grenze für Verzweigungsarbeit', 'Limite de travail de branchement', 'Limite de trabalho de ramificação', 'Limite di lavoro di diramazione', '分支工作量上限', '分岐の計算量上限');
row('CG weights limit', 'Límite de pesos CG', 'Grenze für CG-Gewichte', 'Limite de poids CG', 'Limite de pesos CG', 'Limite dei pesi CG', 'CG 权重上限', 'CG の重み上限');
row('Canonical size', 'Tamaño canónico', 'Kanonische Größe', 'Taille canonique', 'Tamanho canónico', 'Dimensione canonica', '规范化大小', '正規化サイズ');
row('Certificate outside current interval', 'Certificado fuera del intervalo actual', 'Zertifikat außerhalb des aktuellen Intervalls', 'Certificat hors de l’intervalle actuel', 'Certificado fora do intervalo actual', 'Certificato fuori dall’intervallo attuale', '证书不在当前时间区间内', '証明書が現在の区間外です');
row('Clique size', 'Tamaño de clique', 'Cliquengröße', 'Taille de clique', 'Tamanho da clique', 'Dimensione della clique', '团的大小', 'クリークの大きさ');
row('Cut term limit', 'Límite de términos de corte', 'Grenze für Schnittterme', 'Limite de termes de coupe', 'Limite de termos de corte', 'Limite dei termini di taglio', '切割项上限', 'カット項の上限');
row('Cut work limit', 'Límite de trabajo de cortes', 'Grenze für Schnittarbeit', 'Limite de travail des coupes', 'Limite de trabalho de cortes', 'Limite di lavoro dei tagli', '切割工作量上限', 'カット計算量の上限');
row('DP empty', 'Programación dinámica vacía', 'DP ohne Ergebnis', 'Programmation dynamique vide', 'Programação dinâmica vazia', 'Programmazione dinamica vuota', '动态规划结果为空', 'DP の結果が空です');
row('DP table memory limit', 'Límite de memoria de la tabla DP', 'Speichergrenze der DP-Tabelle', 'Limite mémoire de la table DP', 'Limite de memória da tabela DP', 'Limite di memoria della tabella DP', 'DP 表内存上限', 'DP 表のメモリ上限');
row('DP work limit', 'Límite de trabajo DP', 'Arbeitsgrenze der DP', 'Limite de travail DP', 'Limite de trabalho DP', 'Limite di lavoro DP', 'DP 工作量上限', 'DP の計算量上限');
row('Depth', 'Profundidad', 'Tiefe', 'Profondeur', 'Profundidade', 'Profondità', '深度', '深さ');
row('Duplicate JSON key', 'Clave JSON duplicada', 'Doppelter JSON-Schlüssel', 'Clé JSON dupliquée', 'Chave JSON duplicada', 'Chiave JSON duplicata', 'JSON 键重复', 'JSON のキーが重複しています');
row('Duplicate cut', 'Corte duplicado', 'Doppelter Schnitt', 'Coupe dupliquée', 'Corte duplicado', 'Taglio duplicato', '切割重复', 'カットが重複しています');
row('Duplicate rows', 'Filas duplicadas', 'Doppelte Zeilen', 'Lignes dupliquées', 'Linhas duplicadas', 'Righe duplicate', '行重复', '行が重複しています');
row('Duplicate variables', 'Variables duplicadas', 'Doppelte Variablen', 'Variables dupliquées', 'Variáveis duplicadas', 'Variabili duplicate', '变量重复', '変数が重複しています');
row('Duplicate, unsorted or root key entry', 'Entrada de clave duplicada, desordenada o raíz', 'Doppelter, unsortierter oder Wurzeleintrag', 'Entrée de clé dupliquée, non triée ou racine', 'Entrada de chave duplicada, desordenada ou raiz', 'Voce di chiave duplicata, non ordinata o radice', '密钥条目重复、未排序或为根密钥', '鍵項目が重複、未整列、またはルートです');
row('Ed25519 point outside prime-order subgroup', 'Punto Ed25519 fuera del subgrupo de orden primo', 'Ed25519-Punkt außerhalb der Untergruppe primer Ordnung', 'Point Ed25519 hors du sous-groupe d’ordre premier', 'Ponto Ed25519 fora do subgrupo de ordem prima', 'Punto Ed25519 fuori dal sottogruppo di ordine primo', 'Ed25519 点不在素数阶子群内', 'Ed25519 点が素数位数の部分群の外です');
row('Empty CG cut', 'Corte CG vacío', 'Leerer CG-Schnitt', 'Coupe CG vide', 'Corte CG vazio', 'Taglio CG vuoto', 'CG 切割为空', 'CG カットが空です');
row('Enumeration limit', 'Límite de enumeración', 'Enumerationsgrenze', 'Limite d’énumération', 'Limite de enumeração', 'Limite di enumerazione', '枚举上限', '列挙の上限');
row('Envelope schema', 'Esquema de sobre', 'Umschlagschema', 'Schéma d’enveloppe', 'Esquema do envelope', 'Schema della busta', '封装模式不符', 'エンベロープのスキーマ');
row('Expected colon', 'Se esperaba dos puntos', 'Doppelpunkt erwartet', 'Deux-points attendus', 'Esperavam-se dois pontos', 'Attesi i due punti', '应为冒号', 'コロンが必要です');
row('Expected comma', 'Se esperaba una coma', 'Komma erwartet', 'Virgule attendue', 'Esperava-se uma vírgula', 'Attesa una virgola', '应为逗号', 'コンマが必要です');
row('Expected key', 'Se esperaba una clave', 'Schlüssel erwartet', 'Clé attendue', 'Esperava-se uma chave', 'Attesa una chiave', '应为键', 'キーが必要です');
row('Expected object', 'Se esperaba un objeto', 'Objekt erwartet', 'Objet attendu', 'Esperava-se um objeto', 'Atteso un oggetto', '应为对象', 'オブジェクトが必要です');
row('External decision pins required', 'Se requieren referencias externas de la decisión', 'Externe Entscheidungsanker erforderlich', 'Ancres externes de décision requises', 'São necessárias âncoras externas da decisão', 'Sono richieste ancore esterne della decisione', '需要决策的外部锚', '決定の外部アンカーが必要です');
row('External pin mismatch: ', 'Las referencias externas no coinciden: ', 'Externe Anker stimmen nicht überein: ', 'Ancres externes non correspondantes : ', 'Âncoras externas não coincidem: ', 'Ancore esterne non coincidenti: ', '外部锚不一致：', '外部アンカーが不一致です: ');
row('Extra branch node', 'Nodo de ramificación sobrante', 'Überzähliger Verzweigungsknoten', 'Nœud de branchement en trop', 'Nó de ramificação a mais', 'Nodo di diramazione in eccesso', '多余的分支节点', '余分な分岐ノード');
row('Group order', 'Orden de grupos', 'Gruppenreihenfolge', 'Ordre des groupes', 'Ordem dos grupos', 'Ordine dei gruppi', '分组顺序', 'グループの順序');
row('Identity Ed25519 point forbidden', 'Punto identidad Ed25519 prohibido', 'Ed25519-Identitätspunkt verboten', 'Point identité Ed25519 interdit', 'Ponto identidade Ed25519 proibido', 'Punto identità Ed25519 vietato', '禁止 Ed25519 恒等点', 'Ed25519 の単位元は禁止です');
row('Incomplete Huffman tree', 'Árbol de Huffman incompleto', 'Unvollständiger Huffman-Baum', 'Arbre de Huffman incomplet', 'Árvore de Huffman incompleta', 'Albero di Huffman incompleto', '霍夫曼树不完整', 'ハフマン木が不完全です');
row('Incomplete partition', 'Partición incompleta', 'Unvollständige Partition', 'Partition incomplète', 'Partição incompleta', 'Partizione incompleta', '划分不完整', '分割が不完全です');
row('Incomplete tree', 'Árbol incompleto', 'Unvollständiger Baum', 'Arbre incomplet', 'Árvore incompleta', 'Albero incompleto', '树不完整', '木が不完全です');
row('Inconsistent upper bound', 'Cota superior incoherente', 'Widersprüchliche obere Schranke', 'Borne supérieure incohérente', 'Limite superior inconsistente', 'Limite superiore incoerente', '上界不一致', '上界が一貫しません');
row('Input too large', 'Entrada demasiado grande', 'Eingabe zu groß', 'Entrée trop grande', 'Entrada demasiado grande', 'Input troppo grande', '输入过大', '入力が大きすぎます');
row('Integer outside limits', 'Entero fuera de límites', 'Ganzzahl außerhalb der Grenzen', 'Entier hors limites', 'Inteiro fora dos limites', 'Intero fuori dai limiti', '整数超出范围', '整数が範囲外です');
row('Integer size', 'Tamaño del entero', 'Ganzzahlgröße', 'Taille de l’entier', 'Tamanho do inteiro', 'Dimensione dell’intero', '整数大小', '整数の大きさ');
row('Integer too large', 'Entero demasiado grande', 'Ganzzahl zu groß', 'Entier trop grand', 'Inteiro demasiado grande', 'Intero troppo grande', '整数过大', '整数が大きすぎます');
row('Invalid CG complement', 'Complemento CG no válido', 'Ungültiges CG-Komplement', 'Complément CG invalide', 'Complemento CG inválido', 'Complemento CG non valido', 'CG 补集无效', 'CG の補集合が無効です');
row('Invalid Ed25519 point', 'Punto Ed25519 no válido', 'Ungültiger Ed25519-Punkt', 'Point Ed25519 invalide', 'Ponto Ed25519 inválido', 'Punto Ed25519 non valido', 'Ed25519 点无效', 'Ed25519 点が無効です');
row('Invalid Ed25519 point encoding', 'Codificación de punto Ed25519 no válida', 'Ungültige Ed25519-Punktkodierung', 'Codage de point Ed25519 invalide', 'Codificação de ponto Ed25519 inválida', 'Codifica del punto Ed25519 non valida', 'Ed25519 点编码无效', 'Ed25519 点の符号化が無効です');
row('Invalid Ed25519 point length', 'Longitud de punto Ed25519 no válida', 'Ungültige Ed25519-Punktlänge', 'Longueur de point Ed25519 invalide', 'Comprimento de ponto Ed25519 inválido', 'Lunghezza del punto Ed25519 non valida', 'Ed25519 点长度无效', 'Ed25519 点の長さが無効です');
row('Invalid Ed25519 signature length', 'Longitud de firma Ed25519 no válida', 'Ungültige Ed25519-Signaturlänge', 'Longueur de signature Ed25519 invalide', 'Comprimento de assinatura Ed25519 inválido', 'Lunghezza della firma Ed25519 non valida', 'Ed25519 签名长度无效', 'Ed25519 署名の長さが無効です');
row('Invalid Huffman length', 'Longitud de Huffman no válida', 'Ungültige Huffman-Länge', 'Longueur de Huffman invalide', 'Comprimento de Huffman inválido', 'Lunghezza di Huffman non valida', '霍夫曼长度无效', 'ハフマン長が無効です');
row('Invalid Huffman symbol', 'Símbolo de Huffman no válido', 'Ungültiges Huffman-Symbol', 'Symbole de Huffman invalide', 'Símbolo de Huffman inválido', 'Simbolo di Huffman non valido', '霍夫曼符号无效', 'ハフマン記号が無効です');
row('Invalid JSON token', 'Símbolo JSON no válido', 'Ungültiges JSON-Token', 'Jeton JSON invalide', 'Token JSON inválido', 'Token JSON non valido', 'JSON 记号无效', 'JSON トークンが無効です');
row('Invalid JSON type', 'Tipo JSON no válido', 'Ungültiger JSON-Typ', 'Type JSON invalide', 'Tipo JSON inválido', 'Tipo JSON non valido', 'JSON 类型无效', 'JSON の型が無効です');
row('Invalid array length', 'Longitud de array no válida', 'Ungültige Array-Länge', 'Longueur de tableau invalide', 'Comprimento de array inválido', 'Lunghezza dell’array non valida', '数组长度无效', '配列の長さが無効です');
row('Invalid backreference', 'Referencia hacia atrás no válida', 'Ungültiger Rückverweis', 'Référence arrière invalide', 'Referência para trás inválida', 'Riferimento all’indietro non valido', '反向引用无效', '後方参照が無効です');
row('Invalid certificate interval', 'Intervalo del certificado no válido', 'Ungültiges Zertifikatsintervall', 'Intervalle de certificat invalide', 'Intervalo do certificado inválido', 'Intervallo del certificato non valido', '证书时间区间无效', '証明書の区間が無効です');
row('Invalid cut costs', 'Costes de corte no válidos', 'Ungültige Schnittkosten', 'Coûts de coupe invalides', 'Custos de corte inválidos', 'Costi di taglio non validi', '切割成本无效', 'カットのコストが無効です');
row('Invalid cut item', 'Elemento de corte no válido', 'Ungültiges Schnittelement', 'Élément de coupe invalide', 'Item de corte inválido', 'Elemento di taglio non valido', '切割项无效', 'カット項目が無効です');
row('Invalid cycle', 'Ciclo no válido', 'Ungültiger Zyklus', 'Cycle invalide', 'Ciclo inválido', 'Ciclo non valido', '环无效', 'サイクルが無効です');
row('Invalid distance symbol', 'Símbolo de distancia no válido', 'Ungültiges Distanzsymbol', 'Symbole de distance invalide', 'Símbolo de distância inválido', 'Simbolo di distanza non valido', '距离符号无效', '距離記号が無効です');
row('Invalid dynamic counts', 'Recuentos dinámicos no válidos', 'Ungültige dynamische Zähler', 'Comptes dynamiques invalides', 'Contagens dinâmicas inválidas', 'Conteggi dinamici non validi', '动态计数无效', '動的カウントが無効です');
row('Invalid hex', 'Hexadecimal no válido', 'Ungültiges Hex', 'Hexadécimal invalide', 'Hexadecimal inválido', 'Esadecimale non valido', '十六进制无效', '16 進数が無効です');
row('Invalid historical flag', 'Indicador histórico no válido', 'Ungültiges Historienschalter', 'Indicateur historique invalide', 'Indicador histórico inválido', 'Flag storico non valido', '历史标志无效', '履歴フラグが無効です');
row('Invalid identifier', 'Identificador no válido', 'Ungültiger Bezeichner', 'Identifiant invalide', 'Identificador inválido', 'Identificatore non valido', '标识符无效', '識別子が無効です');
row('Invalid input size', 'Tamaño de entrada no válido', 'Ungültige Eingabegröße', 'Taille d’entrée invalide', 'Tamanho de entrada inválido', 'Dimensione di input non valida', '输入大小无效', '入力サイズが無効です');
row('Invalid leaf kind', 'Tipo de hoja no válido', 'Ungültige Blattart', 'Type de feuille invalide', 'Tipo de folha inválido', 'Tipo di foglia non valido', '叶类型无效', '葉の種類が無効です');
row('Invalid length symbol', 'Símbolo de longitud no válido', 'Ungültiges Längensymbol', 'Symbole de longueur invalide', 'Símbolo de comprimento inválido', 'Simbolo di lunghezza non valido', '长度符号无效', '長さ記号が無効です');
row('Invalid output limit', 'Límite de salida no válido', 'Ungültige Ausgabegrenze', 'Limite de sortie invalide', 'Limite de saída inválido', 'Limite di output non valido', '输出上限无效', '出力上限が無効です');
row('Invalid signature', 'Firma no válida', 'Ungültige Signatur', 'Signature invalide', 'Assinatura inválida', 'Firma non valida', '签名无效', '署名が無効です');
row('Invalid split', 'División no válida', 'Ungültige Teilung', 'Séparation invalide', 'Divisão inválida', 'Suddivisione non valida', '分裂无效', '分割が無効です');
row('Invalid stored block', 'Bloque almacenado no válido', 'Ungültiger gespeicherter Block', 'Bloc stocké invalide', 'Bloco armazenado inválido', 'Blocco memorizzato non valido', '存储块无效', '格納ブロックが無効です');
row('Invalid text', 'Texto no válido', 'Ungültiger Text', 'Texte invalide', 'Texto inválido', 'Testo non valido', '文本无效', 'テキストが無効です');
row('JSON array item limit exceeded', 'Límite de elementos del array JSON superado', 'JSON-Arraygrenze überschritten', 'Limite d’éléments du tableau JSON dépassée', 'Limite de itens do array JSON excedido', 'Limite di elementi dell’array JSON superato', 'JSON 数组元素上限已超出', 'JSON 配列の要素上限を超えています');
row('JSON depth', 'Profundidad JSON', 'JSON-Tiefe', 'Profondeur JSON', 'Profundidade JSON', 'Profondità JSON', 'JSON 深度', 'JSON の深さ');
row('JSON node limit exceeded', 'Límite de nodos JSON superado', 'JSON-Knotengrenze überschritten', 'Limite de nœuds JSON dépassée', 'Limite de nós JSON excedido', 'Limite di nodi JSON superato', 'JSON 节点上限已超出', 'JSON ノード上限を超えています');
row('JSON object field limit exceeded', 'Límite de campos del objeto JSON superado', 'JSON-Feldgrenze überschritten', 'Limite de champs d’objet JSON dépassée', 'Limite de campos do objeto JSON excedido', 'Limite di campi dell’oggetto JSON superato', 'JSON 对象字段上限已超出', 'JSON オブジェクトのフィールド上限を超えています');
row('JSON string limit', 'Límite de cadena JSON', 'JSON-Zeichenkettengrenze', 'Limite de chaîne JSON', 'Limite de cadeia JSON', 'Limite di stringa JSON', 'JSON 字符串上限', 'JSON 文字列の上限');
row('JSON string limit exceeded', 'Límite de cadena JSON superado', 'JSON-Zeichenkettengrenze überschritten', 'Limite de chaîne JSON dépassée', 'Limite de cadeia JSON excedido', 'Limite di stringa JSON superato', 'JSON 字符串上限已超出', 'JSON 文字列の上限を超えています');
row('Key ID mismatch', 'El identificador de clave no coincide', 'Schlüsselkennung stimmt nicht überein', 'Identifiant de clé non correspondant', 'O identificador da chave não coincide', 'L’identificatore di chiave non coincide', '密钥标识不一致', '鍵 ID が一致しません');
row('Key absent or wrong role: ', 'Clave ausente o con rol incorrecto: ', 'Schlüssel fehlt oder hat die falsche Rolle: ', 'Clé absente ou rôle incorrect : ', 'Chave ausente ou com papel incorreto: ', 'Chiave assente o ruolo errato: ', '密钥缺失或角色错误：', '鍵がないか役割が違います: ');
row('Key not active at claimed issuance: ', 'Clave no activa en la emisión declarada: ', 'Schlüssel zum angegebenen Ausstellungszeitpunkt nicht aktiv: ', 'Clé inactive à l’émission déclarée : ', 'Chave inactiva na emissão declarada: ', 'Chiave non attiva all’emissione dichiarata: ', '密钥在声称的签发时刻未生效：', '申告された発行時点で鍵が有効ではありません: ');
row('Knapsack bound false', 'Cota de mochila falsa', 'Rucksackschranke falsch', 'Borne de sac à dos fausse', 'Limite da mochila falso', 'Limite dello zaino falso', '背包界不成立', 'ナップサック界が偽です');
row('Knapsack work limit', 'Límite de trabajo de mochila', 'Grenze für Rucksackarbeit', 'Limite de travail du sac à dos', 'Limite de trabalho da mochila', 'Limite di lavoro dello zaino', '背包工作量上限', 'ナップサック計算量の上限');
row('Length repeat overflow', 'Desbordamiento de repetición de longitudes', 'Überlauf bei Längenwiederholung', 'Dépassement de répétition de longueurs', 'Estouro na repetição de comprimentos', 'Overflow nella ripetizione delle lunghezze', '长度重复溢出', '長さの繰り返しが溢れました');
row('Missing cover item', 'Falta un elemento de la cubierta', 'Deckungsobjekt fehlt', 'Élément de couverture manquant', 'Falta um item da cobertura', 'Manca un elemento della copertura', '缺少覆盖元素', 'カバー項目がありません');
row('Missing end-of-block', 'Falta el fin de bloque', 'Blockende fehlt', 'Fin de bloc manquante', 'Falta o fim de bloco', 'Manca la fine del blocco', '缺少块结束符', 'ブロック終端がありません');
row('Missing previous length', 'Falta la longitud anterior', 'Vorherige Länge fehlt', 'Longueur précédente manquante', 'Falta o comprimento anterior', 'Manca la lunghezza precedente', '缺少前一个长度', '直前の長さがありません');
row('No feasible enumeration', 'Enumeración sin solución factible', 'Keine zulässige Enumeration', 'Aucune énumération réalisable', 'Enumeração sem solução viável', 'Nessuna enumerazione ammissibile', '枚举没有可行解', '実行可能な列挙がありません');
row('Nonbinary cut variable', 'Variable de corte no binaria', 'Nichtbinäre Schnittvariable', 'Variable de coupe non binaire', 'Variável de corte não binária', 'Variabile di taglio non binaria', '切割变量不是二元的', 'カット変数が二値ではありません');
row('Noncanonical Ed25519 point', 'Punto Ed25519 no canónico', 'Nichtkanonischer Ed25519-Punkt', 'Point Ed25519 non canonique', 'Ponto Ed25519 não canónico', 'Punto Ed25519 non canonico', 'Ed25519 点不是规范形式', 'Ed25519 点が非正規です');
row('Noncanonical Ed25519 signature scalar', 'Escalar de firma Ed25519 no canónico', 'Nichtkanonischer Ed25519-Signaturskalar', 'Scalaire de signature Ed25519 non canonique', 'Escalar de assinatura Ed25519 não canónico', 'Scalare di firma Ed25519 non canonico', 'Ed25519 签名标量不是规范形式', 'Ed25519 署名スカラーが非正規です');
row('Noncanonical base64', 'Base64 no canónico', 'Nichtkanonisches Base64', 'Base64 non canonique', 'Base64 não canónico', 'Base64 non canonico', 'Base64 不是规范形式', 'Base64 が非正規です');
row('Noncanonical packed nodes', 'Nodos empaquetados no canónicos', 'Nichtkanonische gepackte Knoten', 'Nœuds compactés non canoniques', 'Nós compactados não canónicos', 'Nodi compattati non canonici', '打包节点不是规范形式', '圧縮ノードが非正規です');
row('Not a binary nonnegative knapsack', 'No es una mochila binaria no negativa', 'Keine binäre nichtnegative Rucksackinstanz', 'Pas un sac à dos binaire non négatif', 'Não é uma mochila binária não negativa', 'Non è uno zaino binario non negativo', '不是二元非负背包', '二値非負のナップサックではありません');
row('Not eligible for certification', 'No elegible para certificación', 'Nicht zertifizierungsfähig', 'Non éligible à la certification', 'Não elegível para certificação', 'Non idoneo alla certificazione', '不具备认证资格', '認証の対象ではありません');
row('Objective magnitude', 'Magnitud del objetivo', 'Zielgröße', 'Magnitude de l’objectif', 'Magnitude do objetivo', 'Magnitudine dell’obiettivo', '目标量级', '目的関数の大きさ');
row('Overlapping groups', 'Grupos solapados', 'Überlappende Gruppen', 'Groupes qui se chevauchent', 'Grupos sobrepostos', 'Gruppi sovrapposti', '分组重叠', 'グループが重なっています');
row('Oversubscribed Huffman tree', 'Árbol de Huffman sobresaturado', 'Überbelegter Huffman-Baum', 'Arbre de Huffman sursouscrit', 'Árvore de Huffman sobrescrita', 'Albero di Huffman sovrassegnato', '霍夫曼树过度分配', 'ハフマン木が過飽和です');
row('Packed length', 'Longitud empaquetada', 'Gepackte Länge', 'Longueur compactée', 'Comprimento compactado', 'Lunghezza compattata', '打包长度', '圧縮長');
row('Packed output limit', 'Límite de salida empaquetada', 'Grenze der gepackten Ausgabe', 'Limite de sortie compactée', 'Limite de saída compactada', 'Limite di output compattato', '打包输出上限', '圧縮出力の上限');
row('Packed proof not supported by this runtime', 'Esta ejecución no admite pruebas empaquetadas', 'Gepackte Beweise werden von dieser Laufzeit nicht unterstützt', 'Preuve compactée non prise en charge par cet environnement', 'Prova compactada não suportada por este ambiente', 'Prova compattata non supportata da questo runtime', '此运行环境不支持打包证明', 'この実行環境は圧縮証明に対応していません');
row('Packed size', 'Tamaño empaquetado', 'Gepackte Größe', 'Taille compactée', 'Tamanho compactado', 'Dimensione compattata', '打包大小', '圧縮サイズ');
row('Packed trailing bytes or size', 'Bytes sobrantes o tamaño empaquetado', 'Nachfolgende Bytes oder gepackte Größe', 'Octets résiduels ou taille compactée', 'Bytes residuais ou tamanho compactado', 'Byte residui o dimensione compattata', '打包尾随字节或大小不符', '圧縮データの末尾バイトまたはサイズ');
row('Packed zlib requires 32 KiB window', 'El zlib empaquetado exige ventana de 32 KiB', 'Gepacktes zlib erfordert ein 32-KiB-Fenster', 'Le zlib compacté exige une fenêtre de 32 Kio', 'O zlib compactado exige janela de 32 KiB', 'Lo zlib compattato richiede una finestra di 32 KiB', '打包的 zlib 需要 32 KiB 窗口', '圧縮 zlib は 32 KiB ウィンドウが必要です');
row('Partition work', 'Trabajo de partición', 'Partitionsarbeit', 'Travail de partition', 'Trabalho de partição', 'Lavoro di partizione', '划分工作量', '分割の計算量');
row('Policy binding mismatch', 'La vinculación de la política no coincide', 'Richtlinienbindung stimmt nicht überein', 'Liaison de politique non correspondante', 'A vinculação da política não coincide', 'Il vincolo della politica non coincide', '策略绑定不一致', 'ポリシーの結び付きが一致しません');
row('Policy interval', 'Intervalo de la política', 'Richtlinienintervall', 'Intervalle de politique', 'Intervalo da política', 'Intervallo della politica', '策略时间区间', 'ポリシーの区間');
row('Redundant cover', 'Cubierta redundante', 'Redundante Deckung', 'Couverture redondante', 'Cobertura redundante', 'Copertura ridondante', '覆盖冗余', 'カバーが冗長です');
row('Redundant cut', 'Corte redundante', 'Redundanter Schnitt', 'Coupe redondante', 'Corte redundante', 'Taglio ridondante', '切割冗余', 'カットが冗長です');
row('Registry ID', 'Identificador de registro', 'Registerkennung', 'Identifiant de registre', 'Identificador do registo', 'Identificatore del registro', '登记册标识', 'レジストリ ID');
row('Registry checkpoint mismatch', 'El punto de control del registro no coincide', 'Registerprüfpunkt stimmt nicht überein', 'Point de contrôle du registre non correspondant', 'O ponto de controlo do registo não coincide', 'Il checkpoint del registro non coincide', '登记册检查点不一致', 'レジストリのチェックポイントが一致しません');
row('Registry identity mismatch', 'La identidad del registro no coincide', 'Registeridentität stimmt nicht überein', 'Identité du registre non correspondante', 'A identidade do registo não coincide', 'L’identità del registro non coincide', '登记册身份不一致', 'レジストリの識別が一致しません');
row('Registry sequence mismatch', 'La secuencia del registro no coincide', 'Registerfolge stimmt nicht überein', 'Séquence du registre non correspondante', 'A sequência do registo não coincide', 'La sequenza del registro non coincide', '登记册序号不一致', 'レジストリの順序番号が一致しません');
row('Registry signature invalid', 'Firma del registro no válida', 'Registersignatur ungültig', 'Signature du registre invalide', 'Assinatura do registo inválida', 'Firma del registro non valida', '登记册签名无效', 'レジストリの署名が無効です');
row('Registry stale, future or invalid lifetime', 'Registro caducado, futuro o con vigencia no válida', 'Register abgelaufen, zukünftig oder mit ungültiger Lebensdauer', 'Registre périmé, futur ou à durée invalide', 'Registo expirado, futuro ou com vigência inválida', 'Registro scaduto, futuro o con durata non valida', '登记册已过期、时间在未来或寿命无效', 'レジストリが期限切れ、未来、または寿命が無効です');
row('Request schema', 'Esquema de solicitud', 'Anfrageschema', 'Schéma de requête', 'Esquema do pedido', 'Schema della richiesta', '请求模式不符', '要求のスキーマ');
row('Reserved block', 'Bloque reservado', 'Reservierter Block', 'Bloc réservé', 'Bloco reservado', 'Blocco riservato', '保留块', '予約ブロック');
row('Revoked key: ', 'Clave revocada: ', 'Widerrufener Schlüssel: ', 'Clé révoquée : ', 'Chave revogada: ', 'Chiave revocata: ', '已吊销的密钥：', '失効した鍵: ');
row('Row magnitude/term limit', 'Límite de magnitud o términos de fila', 'Grenze für Zeilengröße oder Terme', 'Limite de magnitude ou de termes de ligne', 'Limite de magnitude ou de termos da linha', 'Limite di magnitudine o di termini della riga', '行的量级或项数上限', '行の大きさまたは項数の上限');
row('Split requires dual leaves', 'La división exige hojas duales', 'Teilung erfordert duale Blätter', 'La séparation exige des feuilles duales', 'A divisão exige folhas duais', 'La suddivisione richiede foglie duali', '分裂需要对偶叶', '分割には双対の葉が必要です');
row('Summary mismatch', 'El resumen no coincide', 'Zusammenfassung stimmt nicht überein', 'Résumé non correspondant', 'O resumo não coincide', 'Il riepilogo non coincide', '摘要不一致', '要約が一致しません');
row('Trailing data or noninteger', 'Datos sobrantes o valor no entero', 'Nachfolgende Daten oder keine Ganzzahl', 'Données résiduelles ou valeur non entière', 'Dados residuais ou valor não inteiro', 'Dati residui o valore non intero', '尾随数据或非整数', '末尾データまたは非整数');
row('Truncated deflate', 'Deflate truncado', 'Abgeschnittenes Deflate', 'Deflate tronqué', 'Deflate truncado', 'Deflate troncato', 'Deflate 被截断', 'Deflate が切れています');
row('Truncated zlib', 'Zlib truncado', 'Abgeschnittenes zlib', 'Zlib tronqué', 'Zlib truncado', 'Zlib troncato', 'zlib 被截断', 'zlib が切れています');
row('Trust schema', 'Esquema de confianza', 'Vertrauensschema', 'Schéma de confiance', 'Esquema de confiança', 'Schema di fiducia', '信任模式不符', '信頼のスキーマ');
row('Unexpected or missing fields: ', 'Campos inesperados o ausentes: ', 'Unerwartete oder fehlende Felder: ', 'Champs inattendus ou manquants : ', 'Campos inesperados ou em falta: ', 'Campi inattesi o mancanti: ', '字段多余或缺失：', '想定外または不足しているフィールド: ');
row('Unknown key role', 'Rol de clave desconocido', 'Unbekannte Schlüsselrolle', 'Rôle de clé inconnu', 'Papel de chave desconhecido', 'Ruolo di chiave sconosciuto', '未知的密钥角色', '不明な鍵の役割');
row('Unknown node', 'Nodo desconocido', 'Unbekannter Knoten', 'Nœud inconnu', 'Nó desconhecido', 'Nodo sconosciuto', '未知节点', '不明なノード');
row('Unpaired surrogate', 'Sustituto no emparejado', 'Unpaariges Surrogat', 'Substitut non apparié', 'Surrogate não emparelhado', 'Surrogato non accoppiato', '未配对的代理项', '対にならないサロゲート');
row('Unproved clique', 'Clique no demostrada', 'Clique nicht bewiesen', 'Clique non prouvée', 'Clique não demonstrada', 'Clique non dimostrata', '团未被证明', 'クリークが証明されていません');
row('Unproved cycle', 'Ciclo no demostrado', 'Zyklus nicht bewiesen', 'Cycle non prouvé', 'Ciclo não demonstrado', 'Ciclo non dimostrato', '环未被证明', 'サイクルが証明されていません');
row('Unproved leaf', 'Hoja no demostrada', 'Blatt nicht bewiesen', 'Feuille non prouvée', 'Folha não demonstrada', 'Foglia non dimostrata', '叶未被证明', '葉が証明されていません');
row('Unproved row contradiction', 'Contradicción de fila no demostrada', 'Zeilenwiderspruch nicht bewiesen', 'Contradiction de ligne non prouvée', 'Contradição de linha não demonstrada', 'Contraddizione di riga non dimostrata', '行矛盾未被证明', '行の矛盾が証明されていません');
row('Unsupported certificate version: use Python for PoVP v1', 'Versión de certificado no admitida: usa Python para PoVP v1', 'Nicht unterstützte Zertifikatsversion: für PoVP v1 Python verwenden', 'Version de certificat non prise en charge : utilisez Python pour PoVP v1', 'Versão de certificado não suportada: use Python para PoVP v1', 'Versione di certificato non supportata: usare Python per PoVP v1', '不支持的证书版本：PoVP v1 请使用 Python', '未対応の証明書版: PoVP v1 には Python を使ってください');
row('Unsupported cut', 'Corte no admitido', 'Nicht unterstützter Schnitt', 'Coupe non prise en charge', 'Corte não suportado', 'Taglio non supportato', '不支持的切割', '未対応のカット');
row('Unsupported policy version', 'Versión de política no admitida', 'Nicht unterstützte Richtlinienversion', 'Version de politique non prise en charge', 'Versão de política não suportada', 'Versione di politica non supportata', '不支持的策略版本', '未対応のポリシー版');
row('Unsupported proof kind', 'Tipo de prueba no admitido', 'Nicht unterstützte Beweisart', 'Type de preuve non pris en charge', 'Tipo de prova não suportado', 'Tipo di prova non supportato', '不支持的证明类型', '未対応の証明の種類');
row('Unsupported report', 'Informe no admitido', 'Nicht unterstützter Bericht', 'Rapport non pris en charge', 'Relatório não suportado', 'Rapporto non supportato', '不支持的报告', '未対応のレポート');
row('Unsupported zlib header', 'Cabecera zlib no admitida', 'Nicht unterstützter zlib-Kopf', 'En-tête zlib non pris en charge', 'Cabeçalho zlib não suportado', 'Intestazione zlib non supportata', '不支持的 zlib 头', '未対応の zlib ヘッダ');
row('Unterminated string', 'Cadena sin terminar', 'Nicht abgeschlossene Zeichenkette', 'Chaîne non terminée', 'Cadeia não terminada', 'Stringa non terminata', '字符串未结束', '文字列が閉じていません');
row('Wrong dual', 'Dual incorrecto', 'Falsches Dual', 'Dual incorrect', 'Dual incorreto', 'Duale errato', '对偶不正确', '双対が違います');
row('Zero coefficient', 'Coeficiente cero', 'Koeffizient null', 'Coefficient nul', 'Coeficiente zero', 'Coefficiente zero', '系数为零', '係数がゼロです');
row('Zero split coefficient', 'Coeficiente de división cero', 'Teilungskoeffizient null', 'Coefficient de séparation nul', 'Coeficiente de divisão zero', 'Coefficiente di suddivisione zero', '分裂系数为零', '分割係数がゼロです');
export function attachEngine(catalog) {
  for (const [en, tr] of Object.entries(rows)) {
    for (const lang of Object.keys(tr)) {
      if (!catalog[lang]) throw new Error('missing language ' + lang);
      catalog[lang].engine[en] = tr[lang];
    }
  }
}
export const ENGINE_KEYS = Object.keys(rows);
