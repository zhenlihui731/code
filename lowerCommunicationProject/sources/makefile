test: Poly.o Client.o Paillier.o test.cpp
	g++ -I../include Poly.o Client.o Paillier.o test.cpp -lntl -lgmp -pthread -o test
Poly.o: Poly.cpp
	g++ -I../include -c Poly.cpp
Client.o: Client.cpp
	g++ -I../include -c Client.cpp
Paillier.o: Paillier.cpp
	g++ -I../include -c Paillier.cpp
clean:
	rm -f *.o test