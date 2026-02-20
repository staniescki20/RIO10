export default function aumentaTela(){
    function aumentaTela(){

        const footer = document.querySelector('footer')
        let footerAltura = footer.offsetHeight
        let footerTop = footer.offsetTop
        const somaAlturaElemento = footerAltura + footerTop;
        if(window.innerHeight - somaAlturaElemento > 0){
            footer.setAttribute('style', `margin-top:${somaAlturaElemento}px;`)
        }
    }
    aumentaTela();
}