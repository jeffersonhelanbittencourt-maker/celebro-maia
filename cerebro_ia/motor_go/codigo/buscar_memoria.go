package main

import (
"encoding/json"
"fmt"
"os"
"path/filepath"
"sort"
"strings"
"unicode"
)

type MemoriaItem struct {
ID              string   `json:"id"`
Area            string   `json:"area"`
Tema            string   `json:"tema"`
Referencia      string   `json:"referencia"`
ResumoEscritura string   `json:"resumo_escritura"`
ValorPrincipio  string   `json:"valor_principio"`
UltimosDias     string   `json:"ultimos_dias"`
Discursos       []string `json:"discursos"`
Assuntos        string   `json:"assuntos"`
Links           []string `json:"links"`
VideosPT        []string `json:"videos_pt"`
ArquivoOrigem   string   `json:"arquivo_origem"`
Score           int      `json:"score,omitempty"`
}

func normalizar(texto string) string {
texto = strings.ToLower(texto)
var b strings.Builder
for _, r := range texto {
switch r {
case 'á', 'à', 'â', 'ã', 'ä':
b.WriteRune('a')
case 'é', 'è', 'ê', 'ë':
b.WriteRune('e')
case 'í', 'ì', 'î', 'ï':
b.WriteRune('i')
case 'ó', 'ò', 'ô', 'õ', 'ö':
b.WriteRune('o')
case 'ú', 'ù', 'û', 'ü':
b.WriteRune('u')
case 'ç':
b.WriteRune('c')
default:
if unicode.IsLetter(r) || unicode.IsDigit(r) || unicode.IsSpace(r) {
b.WriteRune(r)
} else {
b.WriteRune(' ')
}
}
}
return strings.Join(strings.Fields(b.String()), " ")
}

func extrairTermos(consulta string) []string {
stop := map[string]bool{
"o": true, "a": true, "os": true, "as": true, "de": true, "da": true,
"do": true, "das": true, "dos": true, "e": true, "em": true, "no": true,
"na": true, "nos": true, "nas": true, "um": true, "uma": true, "para": true,
"por": true, "com": true, "que": true, "como": true, "qual": true, "quais": true,
}
palavras := strings.Fields(normalizar(consulta))
var termos []string
for _, p := range palavras {
if len(p) >= 2 && !stop[p] {
termos = append(termos, p)
}
}
return termos
}

func pontuar(item MemoriaItem, consultaNorm string, termos []string) int {
temaNorm := normalizar(item.Tema)
assuntosNorm := normalizar(item.Assuntos)
refNorm := normalizar(item.Referencia)
escrituraNorm := normalizar(item.ResumoEscritura)
valorNorm := normalizar(item.ValorPrincipio)
ultimosNorm := normalizar(item.UltimosDias)

score := 0
if consultaNorm != "" && strings.Contains(temaNorm, consultaNorm) {
score += 20
}

for _, t := range termos {
if strings.Contains(temaNorm, t) {
score += 8
}
if strings.Contains(assuntosNorm, t) {
score += 6
}
if strings.Contains(refNorm, t) {
score += 5
}
if strings.Contains(ultimosNorm, t) {
score += 4
}
if strings.Contains(valorNorm, t) {
score += 3
}
if strings.Contains(escrituraNorm, t) {
score += 2
}
}
return score
}

func main() {
if len(os.Args) < 2 {
fmt.Println("[]")
return
}

consulta := strings.Join(os.Args[1:], " ")
consultaNorm := normalizar(consulta)
termos := extrairTermos(consulta)

exePath, err := os.Executable()
baseDir := filepath.Join("..", "..")
if err == nil {
baseDir = filepath.Clean(filepath.Join(filepath.Dir(exePath), ".."))
}

jsonPath := filepath.Join(baseDir, "base_cerebro.json")
conteudo, err := os.ReadFile(jsonPath)
if err != nil {
jsonPath = filepath.Join(".", "base_cerebro.json")
conteudo, err = os.ReadFile(jsonPath)
if err != nil {
fmt.Println("[]")
return
}
}

var itens []MemoriaItem
if err := json.Unmarshal(conteudo, &itens); err != nil {
fmt.Println("[]")
return
}

var resultados []MemoriaItem
for _, item := range itens {
sc := pontuar(item, consultaNorm, termos)
if sc > 0 {
item.Score = sc
resultados = append(resultados, item)
}
}

sort.Slice(resultados, func(i, j int) bool {
if resultados[i].Score == resultados[j].Score {
return resultados[i].ID < resultados[j].ID
}
return resultados[i].Score > resultados[j].Score
})

if len(resultados) > 5 {
resultados = resultados[:5]
}

saida, err := json.MarshalIndent(resultados, "", "  ")
if err != nil {
fmt.Println("[]")
return
}
fmt.Println(string(saida))
}
