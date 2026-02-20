export default function styleEscolha() {
    document.addEventListener('DOMContentLoaded', function () {
        const paragrafo = document.getElementById('fuck');
        const textoEditado = paragrafo.innerHTML.split(',').map(item => {
            return item.replace(/'/g,'').trim(); // Remove as aspas e espaços em branco
        }).map(item => {
            return item.replace(/_/g, ' '); // Substitui underlines por espaços
        });

        if (textoEditado.length > 0) {
            textoEditado[0] = textoEditado[0].slice(1); // Remove o primeiro caractere do primeiro item
            textoEditado[textoEditado.length - 1] = textoEditado[textoEditado.length - 1].slice(0, -1); // Remove o último caractere do último item

            textoEditado.forEach((item, index) => {
                textoEditado[index] = item.charAt(0).toUpperCase() + item.slice(1);
            });
        }

        paragrafo.innerHTML = textoEditado.join(', '); // Adiciona espaços entre os itens após as vírgulas
        console.log(paragrafo.innerText)
    });
}