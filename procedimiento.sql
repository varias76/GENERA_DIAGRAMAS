-- =============================================
-- Autor: El Maestro de S.I.A.
-- Propósito: Ejemplo de lógica para Reingeniería
-- =============================================
CREATE OR REPLACE PROCEDURE PRC_PROCESAR_VENTAS_ANUALES (
    p_cliente_id IN NUMBER,
    p_monto_minimo IN NUMBER
) AS
    v_total_ventas NUMBER;
    v_contador NUMBER := 0;
    v_status VARCHAR2(20);
BEGIN
    -- 1. Acción inicial: Obtener datos
    SELECT SUM(MONTO) INTO v_total_ventas 
    FROM FACTURAS 
    WHERE CLIENTE_ID = p_cliente_id;

    -- 2. Nodo de Decisión (IF)
    IF v_total_ventas > p_monto_minimo THEN
        v_status := 'VIP';
        UPDATE CLIENTES SET CATEGORIA = 'GOLD' WHERE ID = p_cliente_id;
    ELSE
        v_status := 'REGULAR';
        INSERT INTO LOG_REVISIONES (CLIENTE_ID, FECHA) VALUES (p_cliente_id, SYSDATE);
    END IF;

    -- 3. Nodo de Bucle (WHILE/LOOP)
    WHILE v_contador < 5 LOOP
        v_contador := v_contador + 1;
        
        -- Acción dentro del bucle
        INSERT INTO AUDITORIA_PROCESO (STEP, VALOR) VALUES (v_contador, v_total_ventas);
        
        -- Decisión anidada para probar profundidad
        IF v_contador = 3 THEN
            SELECT SYSDATE INTO v_status FROM DUAL;
        END IF;
    END LOOP;

    -- 4. Finalización del flujo normal
    COMMIT;

EXCEPTION
    -- 5. Control de Exepciones y ERrores
    WHEN NO_DATA_FOUND THEN
        ROLLBACK;
        INSERT INTO ERRORES (MSG) VALUES ('No se encontraron facturas');
    
    WHEN OTHERS THEN
        ROLLBACK;
        -- Este activará tu etiqueta personalizada
        DBMS_OUTPUT.PUT_LINE('Error inesperado en el sistema');
END PRC_PROCESAR_VENTAS_ANUALES;