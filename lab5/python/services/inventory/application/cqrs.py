from abc import ABC, abstractmethod


class ICommand[TResponse]: ...


class IQuery[TResponse]: ...


class ICommandHandler[TCommand: ICommand, TResponse](ABC):
    @abstractmethod
    def handle(self, command: TCommand) -> TResponse: ...


class IQueryHandler[TQuery: IQuery, TResponse](ABC):
    @abstractmethod
    def handle(self, query: TQuery) -> TResponse: ...

