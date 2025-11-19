select * from solicitud;
select * from cliente_deudor;
select * from nap;
select * from puertos;

SELECT count(*) from puertos where id_nap=4;

-- busqueda de puertos por NAP

select * from puertos p inner join nap n 
on p.id_nap=n.id_nap where n.numero_nap=204 order by p.puerto_estado;

select * from puertos p inner join nap n 
on p.id_nap=n.id_nap where n.numero_nap=201 and p.puerto_estado='no disponible';


-- PRUEBAS DE TRIGGER ACTUALIZAR ESTADO NAP
-- MODIFICAMOS ESTADO DE PUERTOS PARA VERIFICAR SI EL TRIGGER ACTUALICE EL ESTADO DE LA NAP
update puertos 
set puerto_estado='disponible' where id_puerto between 1 and 1;

-- ver cantidad de puertos por cada nap
select n.numero_nap as numeroNAP, count(p.id_puerto) AS TOTAL_PUERTOS, n.latitud, n.longitud from nap n inner join puertos p
on p.id_nap=n.id_nap group by numero_nap;


-- actualizar estado de multiples puertos de nap determinada

UPDATE puertos
SET puerto_estado = 'no disponible'
WHERE id_nap = 4
  AND puerto_estado = 'disponible';

