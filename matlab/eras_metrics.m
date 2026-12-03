function metrics = eras_metrics(inputs)
%ERAS_METRICS Compute [BER; payload Mbps; goodput Mbps; one-way ms].
% Inputs are [bandwidth Hz; bits/symbol; payload fraction; fixed delay ms;
% Eb/N0 dB; packet bytes; distance km].
bits = inputs(2);
if bits == 0
    metrics = NaN(4, 1);
    return
end

ebn0 = 10^(inputs(5)/10);
if bits <= 2
    ber = 0.5 * erfc(sqrt(ebn0));
else
    constellation = 2^bits;
    ber = (2/bits) * (1 - 1/sqrt(constellation)) * ...
        erfc(sqrt(3*bits*ebn0/(2*(constellation - 1))));
end

packetBits = 8 * inputs(6);
payloadBps = inputs(1) * bits * inputs(3);
packetSuccess = exp(packetBits * log1p(-ber));
propagationMs = inputs(7) * 1e6 / 299792458;
latencyMs = inputs(4) + 1000 * packetBits / payloadBps + propagationMs;
metrics = [ber; payloadBps / 1e6; payloadBps * packetSuccess / 1e6; latencyMs];
end
