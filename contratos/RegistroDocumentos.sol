// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

/// @title Registro de huellas (hash SHA-256) de documentos
/// @notice Guarda quién registró cada huella y cuándo. Una vez registrada no se puede cambiar.
contract RegistroDocumentos {
    struct Registro {
        address autor;   // cuenta que registró la huella
        uint256 fecha;   // timestamp del bloque (segundos desde 1970)
        uint256 bloque;  // número de bloque en el que quedó registrada
    }

    mapping(bytes32 => Registro) private registros;

    event DocumentoRegistrado(bytes32 indexed hash, address indexed autor, uint256 fecha);

    /// @notice Registra la huella de un documento. Falla si ya estaba registrada.
    function registrar(bytes32 hash) external {
        require(registros[hash].fecha == 0, "Documento ya registrado");
        registros[hash] = Registro(msg.sender, block.timestamp, block.number);
        emit DocumentoRegistrado(hash, msg.sender, block.timestamp);
    }

    /// @notice Devuelve los datos del registro (fecha == 0 si no existe).
    function consultar(bytes32 hash) external view returns (address autor, uint256 fecha, uint256 bloque) {
        Registro memory r = registros[hash];
        return (r.autor, r.fecha, r.bloque);
    }
}
