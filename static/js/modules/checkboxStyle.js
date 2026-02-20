export default function checkboxStyle() {
    document.addEventListener('DOMContentLoaded', function () {
        const formCheck = document.getElementById('id_caracteristica');
        
        // Use childNodes para iterar sobre todos os nós, incluindo nós de texto e comentários
        if(formCheck && formCheck.childNodes){
            formCheck.childNodes.forEach((item) => {
                // Verifica se o nó é um elemento HTML
                if (item.nodeType === 1) {
                    // Adiciona as classes apenas se for um elemento HTML
                    item.classList.add('form-check');
                }
            });
        }
        // const listaCheckbox = Array.from(formCheck.childNodes)
        // console.log(listaCheckbox[5])
        const inputCaracteristica = document.querySelectorAll('input[name="caracteristica"]')
        inputCaracteristica.forEach((item) =>{
            item.classList.add('form-check-input');
        })
    });
}
