function updateAnoNascimentoMinValue(value) {
    document.getElementById('ano_nascimento_min_value').textContent = value;
    document.getElementById('ano_nascimento_min').value = value;
}

function updateAnoNascimentoMaxValue(value) {
    document.getElementById('ano_nascimento_max_value').textContent = value;
    document.getElementById('ano_nascimento_max').value = value;
}

function updateAlturaMinValue(value) {
    document.getElementById('altura_min_value').textContent = value;
    document.getElementById('altura_min').value = value;
}

function updateAlturaMaxValue(value) {
    document.getElementById('altura_max_value').textContent = value;
    document.getElementById('altura_max').value = value;
}

function updatePesoMinValue(value) {
    document.getElementById('peso_min_value').textContent = value;
    document.getElementById('peso_min')
}
var anoNascimentoSlider = document.getElementById('ano_nascimento_slider');
noUiSlider.create(anoNascimentoSlider, {
    start: [1983, 2008],
    connect: true,
    range: { 'min': 1900, 'max': 2024 },
    tooltips: [true, true],
    format: {
        to: function (value) { return Math.round(value); },
        from: function (value) { return Number(value); }
    }
});

var anoNascimentoMinValue = document.getElementById('ano_nascimento_min_value');
var anoNascimentoMaxValue = document.getElementById('ano_nascimento_max_value');
var anoNascimentoMinInput = document.getElementById('ano_nascimento_min');
var anoNascimentoMaxInput = document.getElementById('ano_nascimento_max');

anoNascimentoSlider.noUiSlider.on('update', function (values, handle) {
    if (handle === 0) {
        anoNascimentoMinValue.innerHTML = values[0];
        anoNascimentoMinInput.value = values[0];
    } else {
        anoNascimentoMaxValue.innerHTML = values[1];
        anoNascimentoMaxInput.value = values[1];
    }
});

var alturaSlider = document.getElementById('altura_slider');
noUiSlider.create(alturaSlider, {
    start: [150, 200],
    connect: true,
    range: { 'min': 130, 'max': 230 },
    tooltips: [true, true],
    format: {
        to: function (value) { return Math.round(value); },
        from: function (value) { return Number(value); }
    }
});

var alturaMinValue = document.getElementById('altura_min_value');
var alturaMaxValue = document.getElementById('altura_max_value');
var alturaMinInput = document.getElementById('altura_min');
var alturaMaxInput = document.getElementById('altura_max');

alturaSlider.noUiSlider.on('update', function (values, handle) {
    if (handle === 0) {
        alturaMinValue.innerHTML = values[0];
        alturaMinInput.value = values[0];
    } else {
        alturaMaxValue.innerHTML = values[1];
        alturaMaxInput.value = values[1];
    }
});

var pesoSlider = document.getElementById('peso_slider');
noUiSlider.create(pesoSlider, {
    start: [68, 120],
    connect: true,
    range: { 'min': 40, 'max': 150 },
    tooltips: [true, true],
    format: {
        to: function (value) { return Math.round(value); },
        from: function (value) { return Number(value); }
    }
});

var pesoMinValue = document.getElementById('peso_min_value');
var pesoMaxValue = document.getElementById('peso_max_value');
var pesoMinInput = document.getElementById('peso_min');
var pesoMaxInput = document.getElementById('peso_max');

pesoSlider.noUiSlider.on('update', function (values, handle) {
    if (handle === 0) {
        pesoMinValue.innerHTML = values[0];
        pesoMinInput.value = values[0];
    } else {
        pesoMaxValue.innerHTML = values[1];
        pesoMaxInput.value = values[1];
    }
});